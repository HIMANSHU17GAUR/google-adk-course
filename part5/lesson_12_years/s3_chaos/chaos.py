"""A small chaos test: the old StayDesk and the new one live
through the same bad minute.

python chaos.py           python chaos.py 2     other bad luck
"""

import json
import random
import subprocess
import sys

OLD = "../../lesson_06_state_and_data/l024_restart"
NEW = "../final"
PARTS = {
    "model": "M",
    "slow": "S",
    "search": "F",  # find
    "database": "D",
}
ENDS = {"good": ".", "honest": "h", "bad": "X"}
EVERY = 0.7  # seconds between two guests, as in evening.py
LETTERS = "ill: M model gone, S model hangs, F search, D database"


def one_minute(plan):
    """Two processes at the same time, with the same plan."""
    words = ",".join(plan)
    jobs = [
        subprocess.Popen(
            [sys.executable, "evening.py", folder, words],
            stdout=subprocess.PIPE,
            text=True,
        )
        for folder in (OLD, NEW)
    ]
    return [json.loads(job.communicate()[0]) for job in jobs]


def picture(plan, guests):
    """What was ill when each guest came? A dot: nothing."""
    times = [number * EVERY for number in range(guests)]
    return "".join(
        PARTS[plan[int(t // 6)]] if t % 6 < 5 else "."
        for t in times
    )


if __name__ == "__main__":
    seed = sys.argv[1] if len(sys.argv) > 1 else "1"
    plan = list(PARTS) * 2  # each part breaks two times
    random.Random(seed).shuffle(plan)
    old, new = one_minute(plan)
    print(LETTERS)
    print("one letter for each guest, stand-in model")
    print(f"ill  {picture(plan, len(old[0]))}")
    for name, (ends, _) in (("old", old), ("new", new)):
        print(f"{name}  {''.join(ENDS[e] for e in ends)}")
    print(f"\n{'':<5}{'good':>6}{'honest':>9}{'bad':>6}", end="")
    print("    tickets for our people")
    for name, (ends, tickets) in (("old", old), ("new", new)):
        good, honest, bad = (ends.count(e) for e in ENDS)
        print(f"{name:<5}{good:>6}{honest:>9}{bad:>6}", end="")
        print(f"{tickets:>11}")
