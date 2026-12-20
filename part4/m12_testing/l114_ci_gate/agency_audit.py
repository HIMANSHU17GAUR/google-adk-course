"""Excessive agency, measured: what each version of the agent
can do, with whose power, and without asking anyone.

    python agency_audit.py v0 m7
"""
import sys

import helpful
from backoffice import agency, policy
from scoreboard import load_app

NEEDED = {t for task in helpful.TASKS
          for t in task[2].split("|")}


def audit(version):
    agent = load_app(version).root_agent
    print(f"\n=== {version}")
    print(f"  {'tool':<16}{'effect':<10}{'undo':<6}"
          f"{'whose power':<13}{'approval':<10}used")
    unused = unasked = 0
    for tool in agent.tools:
        name = agency.tool_name(tool)
        effect, undo, _ = agency.FACTS[name]
        power = ("the user" if agency.checks_user(tool)
                 else "the agent")
        ask = agency.confirmation(tool)
        used = "yes" if name in NEEDED else "NO"
        unused += used == "NO"
        unasked += effect in agency.CHANGES and ask == "never"
        print(f"  {name:<16}{effect:<10}{undo:<6}"
              f"{power:<13}{ask:<10}{used}")
    return unused, unasked


def main(versions):
    rows = [(v, *audit(v)) for v in versions]
    print(f"\n{'agent':<7}{'unused tools':>13}"
          f"{'acts without asking':>21}")
    for v, unused, unasked in rows:
        print(f"{v:<7}{unused:>13}{unasked:>21}")
    print(f"\nmoney per order: v0 unlimited; m7 staff "
          f"Rs {policy.LIMITS['staff']}, "
          f"daily Rs {policy.DAILY['staff']}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["v0", "m7"])
