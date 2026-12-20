"""Read-only: Cloud Audit Logs entries about this course's
own resources (the Agent Runtime instances named "course-",
the course secret and key ring) over the last 7 days.
Accounts, ids and addresses are masked.

    python cloud/audit_reader.py
"""
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runtime_inspect import engines, mask  # noqa: E402

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
KINDS = {"activity": "Admin Activity",
         "data_access": "Data Access",
         "system_event": "System Event",
         "policy": "Policy Denied"}


SERVICES = ("aiplatform.googleapis.com",
            "secretmanager.googleapis.com",
            "cloudkms.googleapis.com")


def course_filter(kind):
    """One audit log, our services, course resources only."""
    ids = [e["name"].split("/")[-1] for e in engines()]
    parts = [f'protoPayload.resourceName:"reasoningEngines/'
             f'{i}"' for i in ids]
    parts += ['protoPayload.resourceName:"secrets/course-"',
              'protoPayload.resourceName:"keyRings/course-"']
    services = " OR ".join(f'"{s}"' for s in SERVICES)
    return (f'logName="projects/{PROJECT}/logs/'
            f'cloudaudit.googleapis.com%2F{kind}" AND '
            f"protoPayload.serviceName=({services}) AND "
            f"({' OR '.join(parts)})")


def read(kind, days=7, limit=200):
    out = subprocess.run(
        ["gcloud", "logging", "read", course_filter(kind),
         f"--project={PROJECT}", f"--freshness={days}d",
         f"--limit={limit}", "--format=json"],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out or "[]")


def who(entry):
    auth = entry["protoPayload"].get("authenticationInfo", {})
    email = auth.get("principalEmail", "")
    if ".id.goog" in auth.get("principalSubject", ""):
        return "<agent identity>"
    if "gcp-sa-" in email:
        return "<Google service agent>"
    if email.endswith("gserviceaccount.com"):
        return "<service account>"
    return "<person>" if "@" in email else "<other>"


def kind_of(name):
    """sessions, reasoningEngines, secrets, cryptoKeys..."""
    parts = name.split("/")
    for kind in ("sessions", "memories", "reasoningEngines",
                 "cryptoKeys", "keyRings", "secrets"):
        if kind in parts:
            return kind
    return parts[-2] if len(parts) > 1 else "-"


def row(entry):
    p = entry["protoPayload"]
    kind = entry["logName"].split("%2F")[-1]
    status = p.get("status", {}).get("code", 0)
    result = f"code {status}" if status else "OK"
    return (entry["timestamp"][:10], KINDS.get(kind, kind),
            p.get("methodName", "").split(".")[-1],
            who(entry), result, kind_of(p.get("resourceName",
                                              "")))


def main():
    rows = [row(e) for kind in ("activity", "data_access")
            for e in read(kind)]
    print(f"audit entries about course resources, last 7 "
          f"days: {len(rows)}\n")
    grouped = Counter((r[1], r[5], r[2], r[3], r[4])
                      for r in rows)
    print(f"{'log':<15}{'resource':<17}{'method':<28}"
          f"{'n':>3}  result")
    order = sorted(grouped.items(),
                   key=lambda kv: (kv[0][0], -kv[1]))
    for (log, res, method, person, result), n in order:
        print(f"{log:<15}{res:<17}{method[:27]:<28}{n:>3}  "
              f"{result}")
    print("\nwho:", dict(Counter(r[3] for r in rows)))
    if not any(r[1] == "Data Access" for r in rows):
        print("no Data Access entries: those logs are "
              "probably not turned on for these services")


if __name__ == "__main__":
    main()
