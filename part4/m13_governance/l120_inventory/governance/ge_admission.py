"""Admission review before an admin registers an agent in
Gemini Enterprise: the request (governance/ge_requests/)
is checked against the agent's tier, approval and the
company's rules for agents that employees can use.

    python -m governance.ge_admission
"""
import json
import sys
from datetime import date

import yaml

from .inventory import HOME, build
from .tiers import check, tier

BROAD = {"allUsers", "allAuthenticatedUsers"}


def review(req, entry, approvals):
    level = tier(entry)[0]
    personal = any("personal data" in t["capability"]
                   for t in entry["tools"])
    rules = [
        ("approved for this exact version",
         check(entry, level, approvals, date.today())[0]),
        ("an employee-facing agent",
         entry.get("users") == "staff"),
        ("its own agent identity",
         req["identity"] == "agent identity"),
        ("user data through the user's own token",
         not personal or "OAuth" in req["user_data"]),
        ("tier 3 is shared with named groups only",
         level < 3 or all(s.startswith("group:")
                          for s in req["share_with"])),
        ("never shared with everyone",
         not BROAD & set(req["share_with"])),
        ("Model Armor on prompts and responses",
         bool(req["model_armor"])
         and all(req["model_armor"].values())),
        ("tier 2 and 3 go through Agent Gateway",
         level < 2 or req["agent_gateway"]),
        ("audit logs on", req["audit_logs"]),
    ]
    return level, [name for name, ok in rules if not ok]


def main(approvals=None):
    approvals = approvals or yaml.safe_load(
        (HOME / "governance" / "approvals.yaml").read_text())
    inventory = {e["module"]: e for e in build()[0]}
    admitted = 0
    for path in sorted((HOME / "governance" /
                        "ge_requests").glob("*.json")):
        req = json.loads(path.read_text())
        level, failed = review(req, inventory[req["agent"]],
                               approvals)
        admitted += not failed
        print(f"{path.stem} (tier {level}): "
              f"{'ADMIT' if not failed else 'REFUSE'}")
        for name in failed:
            print(f"   - {name}")
    return admitted


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
