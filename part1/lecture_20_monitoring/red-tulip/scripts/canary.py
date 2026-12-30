"""The new release, but only for a few customers: python -m scripts.canary 25   (25 percent)"""

import hashlib
import sys

from scripts.report import read, table


def release_for(user: str, percent: int) -> str:
    """The same customer always gets the same release."""
    number = int(hashlib.sha256(user.encode()).hexdigest(), 16) % 100
    return "2" if number < percent else "1"


if __name__ == "__main__":
    percent = int(sys.argv[1])
    customers = [f"customer {i}" for i in range(1000)]
    new = sum(release_for(c, percent) == "2" for c in customers)
    print(f"{new} of 1000 customers get the new release")
    if len(sys.argv) > 2:
        rows = table(read(*sys.argv[2:]), "release")
        cost = {r: x["dollars"] / x["answers"] * 1000 for r, x in rows.items()}
        for r in sorted(cost):
            print(f"release {r}: {rows[r]['answers']} answers, {cost[r]:.2f} dollars for 1000")
        more = cost["2"] / cost["1"]
        print("STOP, go back" if more > 1.5 else "fine, give it to more people", f"({more:.1f} times the cost)")
