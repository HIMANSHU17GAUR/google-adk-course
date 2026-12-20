"""Risk tiers and approvals. The tier comes from what an
agent can do and who uses it; the tier decides who must
approve it and for how long. An approval is for one exact
version (its fingerprint) and expires. No model.

    python -m governance.tiers
"""
import sys
from datetime import date

import yaml

from .inventory import HOME, build

HIGH = {"moves money", "sends messages anywhere",
        "runs code", "reads personal data in bulk"}
MEDIUM = {"reads personal data", "changes records",
          "messages customers on file",
          "reads untrusted content",
          "calls an outside service"}
APPROVERS = {1: ["owner"], 2: ["owner", "security"],
             3: ["owner", "security", "business"]}
MONTHS = {1: 24, 2: 12, 3: 6}       # longest approval


def tier(entry):
    caps = {t["capability"] for t in entry["tools"]}
    why = sorted(caps & HIGH)
    if ({"reads personal data", "reads personal data in bulk"}
            & caps and "reads untrusted content" in caps
            and "sends messages anywhere" in caps):
        why.append("the lethal trifecta")
    if why:
        return 3, why
    why = sorted(caps & MEDIUM)
    if entry.get("users") == "public":
        why.append("open to the public")
    if entry.get("decides_about_people"):
        why.append("decides about people")
    if why:
        return 2, why
    return 1, ["reads public text only" if caps
               else "no tools"]


def months(start, end):
    return (end.year - start.year) * 12 + end.month \
        - start.month


def check(entry, level, approvals, today):
    """(ok, why) for the agent as it is in the code today."""
    record = approvals.get(entry["module"])
    if not record:
        return False, "NOT APPROVED"
    if record["fingerprint"] != entry["fingerprint"]:
        return False, (f"CHANGED: {record['fingerprint'][:6]}"
                       f" -> {entry['fingerprint'][:6]}")
    roles = {a["role"] for a in record["approved_by"]}
    missing = [r for r in APPROVERS[level] if r not in roles]
    if missing:
        return False, f"needs {', '.join(missing)} approval"
    if record["expires"] <= today:
        return False, f"EXPIRED {record['expires']}"
    if months(record["date"], record["expires"]) \
            > MONTHS[level]:
        return False, f"longer than {MONTHS[level]} months"
    return True, f"valid until {record['expires']}"


def request(entry, level, why):
    """An approval request a person can read and sign."""
    lines = [f"# Approval request: {entry.get('name')}",
             f"- module: {entry['module']}",
             f"- fingerprint: {entry['fingerprint']}",
             f"- tier {level}: {'; '.join(why)}",
             f"- owner: {entry.get('owner') or 'NONE'}",
             f"- approvers needed: "
             f"{', '.join(APPROVERS[level])}",
             f"- longest approval: {MONTHS[level]} months",
             "- tools:"]
    lines += [f"  - {t['name']}: {t['capability']}; a person "
              f"approves: {t['approval']}"
              for t in entry["tools"]]
    return "\n".join(lines) + "\n"


def main():
    inventory, _ = build()
    approvals = yaml.safe_load(
        (HOME / "governance" / "approvals.yaml").read_text())
    today = date.today()
    print(f"{'module':<14}{'tier':<5}{'approval':<26}why")
    others = 0
    for e in sorted(inventory, key=lambda e: e["module"]):
        level, why = tier(e)
        if not e["registered"]:
            others += 1
            continue
        if e.get("status") == "retired":
            state = "retired: must not run"
        else:
            state = check(e, level, approvals, today)[1]
        print(f"{e['module'][11:]:<14}{level:<5}"
              f"{state:<26}{', '.join(why)}")
        if "--request" in sys.argv and not state.startswith(
                ("valid", "retired")):
            out = HOME / "runs" / f"request_{e['agent']}.md"
            out.parent.mkdir(exist_ok=True)
            out.write_text(request(e, level, why))
    print(f"\n{others} unregistered agents: no tier, no "
          f"approval, so they must not run anywhere")


if __name__ == "__main__":
    main()
