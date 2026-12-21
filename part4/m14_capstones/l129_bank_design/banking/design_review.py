"""A design review before any code: the bank assistant's
design (banking/design.yaml) goes through module 13's tier
rules, the regulation triage and the company's rules, and
comes out with required controls and design changes.
NOT legal advice. No model.

    python -m banking.design_review
"""
from pathlib import Path

import yaml

from governance.regulation import WHEN, UseCase, classify
from governance.tiers import APPROVERS, tier

HERE = Path(__file__).resolve().parent
RISKY = {"moves money", "changes records"}


def main():
    d = yaml.safe_load((HERE / "design.yaml").read_text())
    tools = [{"name": t, "capability": f["capability"],
              "approval": "never"}
             for f in d["features"] for t in f["tools"]]
    level, why = tier({"tools": tools, "users": d["users"]})
    print(f"{d['name']}: tier {level} ({', '.join(why)})")
    print(f"approvers: {', '.join(APPROVERS[level])}\n")
    print(f"{'feature':<38}{'EU AI Act':<14}design change")
    for f in d["features"]:
        case = UseCase(f["name"], f.get("purpose", "banking"),
                       talks_to_public=d["users"] == "public")
        category, _ = classify(case)
        change = "-"
        if category == "high-risk":
            change = "scoring code decides; agent explains"
        elif f["capability"] in RISKY:
            change = "the customer confirms each one"
        elif "untrusted" in f["capability"]:
            change = "screen uploads; no tools after reading"
        print(f"{f['name']:<38}{category:<14}{change}")
    print("\nalso required: security log, kill switch, "
          "budget, pseudonyms, Model Armor, release gate, "
          "fairness tests")
    print(f"high-risk duties {WHEN['high-risk']}; India: "
          "DPDP from May 2027; RBI FREE-AI recommendations")


if __name__ == "__main__":
    main()
