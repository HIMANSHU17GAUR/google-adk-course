"""From loose notes to a time line, and to the numbers.

python timeline.py            sorts the notes of the night
python timeline.py numbers    how long did each part take?
"""

import sys
from pathlib import Path

MESSAGES = 120  # an hour in this night (invented)
MONTH = 40_000  # messages in one month (invented)
GOAL = 0.995  # our promise: so many get an answer


def minute(clock):
    """Minutes after 12:00, so 00:04 comes after 23:58."""
    hours, minutes = map(int, clock.split(":"))
    return (hours - 12) % 24 * 60 + minutes


def read(file="notes.txt"):
    lines = Path(file).read_text().splitlines()
    rows = [
        [cell.strip() for cell in line.split("|")]
        for line in lines
        if not line.startswith("#")
    ]
    return sorted(rows, key=lambda row: minute(row[0]))


def numbers(rows):
    at = {mark: minute(clock) for clock, _, _, mark in rows}
    harm = at["repaired"] - at["harm"]
    return {
        "hidden: from change to harm": at["harm"] - at["cause"],
        "until the alert was sent": at["alert"] - at["harm"],
        "until a person knew it": at["noticed"] - at["harm"],
        "then, until the repair": at["repaired"] - at["noticed"],
        "guests had no answer": harm,
    }


def budget(minutes):
    """Messages that failed, and how many may fail in a month."""
    return MESSAGES * minutes / 60, MONTH * (1 - GOAL)


if __name__ == "__main__":
    rows = read()
    print("an invented night, for practice: 9 to 10 January 2027")
    if len(sys.argv) == 1:
        for clock, where, what, mark in rows:
            mark = "" if mark == "-" else mark
            print(f"{clock}  {where:<6}{what:<46}{mark}".rstrip())
    else:
        for name, minutes in numbers(rows).items():
            print(f"{name:<38}{minutes:>5} min")
        lost, may = budget(numbers(rows)["guests had no answer"])
        print(f"{'messages without an answer':<38}{lost:>5.0f}")
        name = "of our error budget for the month"
        print(f"{name:<38}{lost / may:>5.0%}")
