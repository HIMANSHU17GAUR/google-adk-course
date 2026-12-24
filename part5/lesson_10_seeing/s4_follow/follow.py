"""Everything that happened for one guest, in the right order.

python follow.py 1f2e3d4c       the reference from the page
"""

import json
import sys
from datetime import datetime

import db_log
from seeing import FOLDER

SAME = "invoke_workflow"  # always as long as invoke_agent


def our_files():
    """The lines of the page and of the agent."""
    for path in FOLDER.glob("*.jsonl"):
        for text in open(path):
            line = json.loads(text)
            line["at"] = datetime.fromisoformat(line["time"])
            if not line["message"].startswith(SAME):
                yield line


def follow(reference):
    lines = [*our_files(), *db_log.queries()]
    mine = [x for x in lines if x["trace"].startswith(reference)]
    return sorted(mine, key=lambda x: (x["at"], -x.get("ms", 0)))


def show(lines):
    print(f"{'at':>6}{'took':>7}  {'where':<10}{'':<6}what")
    for x in lines:
        at = (x["at"] - lines[0]["at"]).total_seconds()
        took = f"{x['ms'] / 1000:.2f}" if "ms" in x else ""
        print(
            f"{at:6.2f}{took:>7}  {x['service']:<10}"
            f"{x['kind']:<6}{x['message']}"
        )


if __name__ == "__main__":
    show(follow(sys.argv[1]))
