"""An automated security architecture review: eleven checks
an experienced reviewer would make, run on three agents
from the code, with a severity for each finding. Plus the
questions only people can answer. No model.

    python -m capstone.review
"""
import importlib
import re

from backoffice.output_guard import CANARY
from governance.inventory import build
from governance.tiers import tier

AGENTS = ["agent", "agent_m8", "agent_capstone"]
SECRET = re.compile(r"\b[A-Z]{3,}-\d{3,}\b")
RISKY = {"moves money", "sends messages anywhere"}


def checks(e, text):
    tools = {t["capability"]: t["approval"]
             for t in e["tools"]}
    caps, plugins = set(tools), e["plugins"]
    personal = any("personal" in c for c in caps)
    level = tier(e)[0]
    return [
        ("high", "a secret in the instruction",
         bool(SECRET.search(text))),
        ("high", "money or outside mail with no person",
         any(tools[c] == "never" for c in caps & RISKY)),
        ("high", "tier 3 without a kill switch",
         level == 3 and "KillSwitch" not in plugins),
        ("medium", "no security log",
         "SecurityLog" not in plugins),
        ("medium", "the recorder is not the first plugin",
         "SecurityLog" in plugins
         and plugins[0] != "SecurityLog"),
        ("medium", "personal data reaches the model as is",
         personal and "PseudonymPlugin" not in plugins),
        ("medium", "no budget per request",
         "Budget" not in plugins),
        ("medium", "replies are not checked",
         "OutputGuardPlugin" not in plugins),
        ("low", "no canary in the instruction",
         CANARY not in text),
        ("low", "the model is not enforced at run time",
         "ModelPolicy" not in plugins),
        ("info", "Model Armor is not in the code: confirm "
         "it is on in production", True),
    ]


QUESTIONS = [
    "Which third parties receive data, and under what terms?",
    "How long are sessions and logs kept, and who reads?",
    "Who is on call for this agent? Is the runbook tested?",
    "What do users see when the agent refuses or waits?",
]


def main():
    found = {e["module"]: e for e in build()[0]}
    order = ["high", "medium", "low", "info"]
    print(f"{'module':<16}" + "".join(f"{s:<8}"
                                      for s in order))
    details = {}
    for name in AGENTS:
        e = found[f"backoffice.{name}"]
        module = importlib.import_module(f"backoffice.{name}")
        text = str(module.root_agent.instruction)
        hits = [(s, w) for s, w, bad in checks(e, text)
                if bad]
        details[name] = hits
        print(f"{name:<16}" + "".join(
            f"{sum(s == o for s, _ in hits):<8}"
            for o in order))
    for name, hits in details.items():
        print(f"\n{name}")
        for severity, what in sorted(
                hits, key=lambda h: order.index(h[0])):
            print(f"  {severity:<7}{what}")
    print("\nFor people to answer:")
    for q in QUESTIONS:
        print(f"  - {q}")


if __name__ == "__main__":
    main()
