"""Policy as code: check every agent against the company's
rules (governance/rules.yaml) and fail the build on any
violation. Runs in CI next to lesson 114's gate. No model.

    python -m governance.policy_check
"""
import sys
from datetime import date

import yaml

from .inventory import HOME, build
from .tiers import check, tier

APPROVED = yaml.safe_load(
    (HOME / "governance" / "models.yaml").read_text())
APPROVALS = yaml.safe_load(
    (HOME / "governance" / "approvals.yaml").read_text())
RISKY = {"moves money", "sends messages anywhere"}


def applies(when, e, level):
    if when == "all":
        return True
    if when.startswith("tier "):
        return level >= int(when[5:])
    if when == "personal data":
        return any("personal data" in t["capability"]
                   for t in e["tools"])
    if when == "public":
        return e.get("users") == "public"
    if when == "production":
        return e.get("status") == "production"
    raise ValueError(f"unknown 'when': {when}")


def holds(require, e, level):
    kind, _, arg = require.partition(" ")
    if kind == "plugin":
        return arg in e["plugins"]
    if kind == "person_approves":
        return all(t["approval"] != "never"
                   for t in e["tools"]
                   if t["capability"] in RISKY)
    if kind == "approved_model":
        return APPROVED.get(e["model"], {}).get("use") \
            == "agents"
    if kind == "tools_classified":
        return all(t["capability"] != "UNKNOWN"
                   for t in e["tools"])
    if kind == "approval":
        return check(e, level, APPROVALS, date.today())[0]
    return bool(e.get(kind))


def violations():
    rules = yaml.safe_load(
        (HOME / "governance" / "rules.yaml").read_text())
    inventory, _ = build()
    found = []
    for e in inventory:
        if e.get("status") == "retired":
            continue
        level = tier(e)[0]
        for r in rules:
            if not e["registered"] and r["id"] != "P01":
                continue
            if (applies(r["when"], e, level)
                    and not holds(r["require"], e, level)):
                found.append((e["module"][11:], r["id"],
                              r["rule"]))
    return found


def main():
    found = violations()
    by_agent = {}
    for agent, rule_id, rule in found:
        by_agent.setdefault(agent, []).append(rule_id)
    for agent, ids in sorted(by_agent.items(),
                             key=lambda x: -len(x[1])):
        if ids == ["P01"]:
            continue
        print(f"{agent:<16}{' '.join(ids)}")
    shadow = sum(ids == ["P01"] for ids in by_agent.values())
    print(f"{'unregistered':<16}P01 x {shadow}")
    rules = {r: t for _, r, t in found}
    print()
    for rule_id in sorted(rules):
        print(f"{rule_id} {rules[rule_id]}")
    print(f"\n{len(found)} violations: "
          f"{'build FAILS' if found else 'build passes'}")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
