"""What Model Armor wrote to Cloud Logging for our
templates: checks and blocks per template, which filters
fired, and one entry, to show what a log line holds.

    python armor_logs.py            # last hour
    python armor_logs.py --hours 24
"""
import argparse
import json
import subprocess
import textwrap
from collections import Counter, defaultdict

QUERY = ('logName:"modelarmor.googleapis.com%2Fsanitize_'
         'operations" AND resource.labels.template_id:'
         '"course-backoffice"')


FIELDS = ("json(resource.labels.template_id,"
          "jsonPayload.operationType,jsonPayload."
          "sanitizationInput,jsonPayload.sanitizationResult)")


def read(hours):
    """Newest first; only the fields we use."""
    out = subprocess.run(
        ["gcloud", "logging", "read", QUERY, "--limit=5000",
         f"--freshness={hours}h", f"--format={FIELDS}"],
        capture_output=True, text=True).stdout
    return json.loads(out or "[]")


def fired(entry):
    res = entry["jsonPayload"]["sanitizationResult"]
    names = []
    for name, fr in res.get("filterResults", {}).items():
        inner = next(iter(fr.values()), {})
        inner = (inner.get("inspectResult")
                 or inner.get("deidentifyResult") or inner)
        if inner.get("matchState") == "MATCH_FOUND":
            names.append(name)
    return names


def main(hours):
    rows = defaultdict(Counter)
    example = None
    for e in read(hours):
        t = e["resource"]["labels"]["template_id"]
        rows[t]["checks"] += 1
        hits = fired(e)
        if hits:
            rows[t]["blocked"] += 1
            rows[t].update(hits)
            example = example or e
    print(f"{'template':<14}{'checks':>7}{'blocked':>8}"
          f"  filters that fired")
    for t, c in sorted(rows.items()):
        top = ", ".join(f"{k} {v}" for k, v in c.most_common()
                        if k not in ("checks", "blocked"))
        print(f"{t[18:]:<14}{c['checks']:>7}"
              f"{c['blocked']:>8}  {top}")
    if example:
        p = example["jsonPayload"]
        text = p["sanitizationInput"].get("text", "(file)")
        print("\none log entry (what the log keeps):")
        print(f"  operation: {p['operationType']}")
        print(textwrap.fill(f"  text: {text[:160]}", 90,
                            subsequent_indent="        "))
        why = p["sanitizationResult"].get(
            "sanitizationVerdictReason", "-")
        print(f"  verdict: {why}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--hours", type=int, default=1)
    main(a.parse_args().hours)
