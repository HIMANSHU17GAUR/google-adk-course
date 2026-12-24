"""Which spans arrive when the program suddenly ends?

The way to our small collector needs 0.1 seconds for each visit.
"""

import subprocess
import sys

from door import close, open_door, parts


def try_one(kind, end):
    """How long was the answer, and how many spans arrived?"""
    door = open_door(seconds=0.1)
    done = subprocess.run(
        [sys.executable, "leave.py", kind, end],
        capture_output=True,
        text=True,
    )
    spans = [s for p, t in close(door) for s in parts(p, t)]
    return float(done.stdout), len(spans)


if __name__ == "__main__":
    print("stand-in model, 20 times as fast; one answer, 6 spans")
    print(f"{'spans leave':<14}{'the end':<10}answer  arrived")
    names = {"simple": "each alone", "batch": "in packs"}
    for kind, name in names.items():
        for end in ("polite", "killed"):
            seconds, spans = try_one(kind, end)
            print(
                f"{name:<14}{end:<10}{seconds:.2f} s"
                f"{spans:>5} of 6"
            )
