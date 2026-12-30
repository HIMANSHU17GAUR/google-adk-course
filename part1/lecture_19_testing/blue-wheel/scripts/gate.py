"""May this version go out? python -m scripts.gate exam 4:gemini-3.5-flash-lite 18

It reads the report of scripts.compare, and it ends with 0 (yes) or 1 (no).
"""

import json
import sys
from pathlib import Path

from scripts.make_set import read_table
from scripts.metrics import CHANGE

HERE = Path(__file__).parents[1]


def surprises(answers: list[dict], expected: dict[str, list]) -> list[str]:
    """The agent has changed a booking, and nobody had asked for it."""
    found = []
    for answer in answers:
        allowed = [[call.name, call.args] for call in expected[answer["id"]]]
        for name, values in answer["calls"]:
            if name in CHANGE and [name, values] not in allowed:
                found.append(f"{answer['id']}: {name} {values}")
    return found


def main(table: str, version: str, minimum: int) -> int:
    file = HERE / f"reports/{table}_{version.replace(':', '_')}.json"
    answers = json.loads(file.read_text())
    expected = {id: calls for id, _, calls, _ in read_table(table)}
    right = sum(answer["right"] for answer in answers)
    bad = surprises(answers, expected)

    print(f"{right} of {len(answers)} are right, and we want at least {minimum}.")
    for line in bad:
        print("a change that nobody wanted ->", line)
    if right >= minimum and not bad:
        print("The gate is open.")
        return 0
    print("The gate stays closed.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))
