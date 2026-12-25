"""StayDesk on bad days: before and after our preparation.

python bad_days.py         a table: good, honest, ERROR or LEFT
python bad_days.py price   the words that this guest sees
"""

import json
import subprocess
import sys
from textwrap import wrap

OLD = "../../lesson_06_state_and_data/l024_restart"
NEW = "../final"
GOOD = {"price": "8,400", "breakfast": "10:30", "fire": "112"}
DAYS = {
    "nothing": "all is well",
    "model": "model gone",
    "slow": "model hangs",
    "search": "search gone",
    "database": "database gone",
}


def judge(ask, words):
    """good: the fact. honest: no fact, but a way to a person."""
    if not words:
        return "LEFT"
    if GOOD[ask] in words:
        return "good"
    helps = "front desk" in words or "person" in words
    return "honest" if helps else "ERROR"


def both():
    """Each StayDesk is a process of its own."""
    jobs = [
        subprocess.Popen(
            [sys.executable, "guests.py", folder],
            stdout=subprocess.PIPE,
            text=True,
        )
        for folder in (OLD, NEW)
    ]
    return [
        dict(map(json.loads, job.communicate()[0].splitlines()))
        for job in jobs
    ]


def table(old, new):
    print("stand-in model; a guest waits 10 seconds, then leaves")
    print(f"{'':<14} {'the old StayDesk':<29} with preparation")
    asks = " ".join(f"{ask:<9}" for ask in [*GOOD, *GOOD])
    print(f"{'':<14} {asks}".rstrip())
    for day, name in DAYS.items():
        cells = [
            judge(ask, side[day][ask][0])
            for side in (old, new)
            for ask in GOOD
        ]
        row = " ".join(f"{cell:<9}" for cell in cells)
        print(f"{name:<14} {row}".rstrip())


def words(old, new, ask):
    print(f"stand-in model; the guest asks about: {ask}")
    for day, name in list(DAYS.items())[1:]:
        for who, side in (("old", old), ("new", new)):
            text, seconds = side[day][ask]
            text = text or "(nothing, the guest has left)"
            lines = wrap(text, 54, max_lines=2)
            print(f"{name:<14}{who}{seconds:5.1f} s  {lines[0]}")
            for line in lines[1:]:
                print(" " * 26 + line)
            name = ""


if __name__ == "__main__":
    if len(sys.argv) > 1:
        words(*both(), sys.argv[1])
    else:
        table(*both())
