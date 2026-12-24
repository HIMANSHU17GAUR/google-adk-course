"""The promise (SLO), and how much may go wrong (the budget).

python budget.py 99.5 30        percent, days
"""

import sys
from datetime import timedelta

ANSWERS = 120_000  # StayDesk in 30 days: 30 x 4,000 (invented)


def budget(percent, days):
    """The part that may fail, and the same as a time."""
    part = (100 - percent) / 100
    return part, timedelta(days=days) * part


def words(time):
    minutes = round(time.total_seconds() / 60)
    days, minutes = divmod(minutes, 24 * 60)
    hours, minutes = divmod(minutes, 60)
    parts = ((days, "d"), (hours, "h"), (minutes, "min"))
    return " ".join(f"{n} {unit}" for n, unit in parts if n)


if __name__ == "__main__":
    percent, days = float(sys.argv[1]), int(sys.argv[2])
    print(f"the promise   bad time in {days} days   bad answers")
    for number in sorted({99, percent, 99.9, 99.99}):
        part, time = budget(number, days)
        bad = round(ANSWERS * part)
        print(
            f"{number:g} %".ljust(14) + f"{words(time):<20}",
            end="",
        )
        print(f"{bad:,} of {ANSWERS:,}")
    part, _ = budget(percent, days)
    print(f"\nburn rate, for {percent:g} %:")
    print("burn    bad answers   the budget is empty after")
    for burn in (1, 6, 14.4, 100):
        empty = words(timedelta(days=days / burn))
        print(f"{burn:<8}{burn * part:<14.1%}{empty}")
