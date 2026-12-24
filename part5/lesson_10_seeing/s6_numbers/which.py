"""Which tool fails, in which hotel, and since when?

python which.py          tools and hotels, from 21:00
python which.py time     the bad pair, every 10 minutes
"""

import json
import sys
from collections import Counter

from evening import FILE

BAD = ("garden", "check_rooms")


def failures(name_of):
    """{name: (calls, failed)}; name_of gives a line its group."""
    calls, failed = Counter(), Counter()
    for text in open(FILE):
        line = json.loads(text)
        name = name_of(line) if "tool" in line else None
        if name:
            calls[name] += 1
            failed[name] += line["outcome"] == "error"
    return {name: (calls[name], failed[name]) for name in calls}


def pair(line):
    return line["hotel"], line["tool"]


def late_pair(line):
    return pair(line) if line["time"][11:13] >= "21" else None


def ten_minutes(line):
    clock = line["time"][11:15] + "0"
    good = pair(line) == BAD and "20:30" <= clock < "22:00"
    return (clock, "") if good else None


if __name__ == "__main__":
    by_time = "time" in sys.argv
    table = failures(ten_minutes if by_time else late_pair)
    print(
        "generated data;",
        " ".join(BAD) if by_time else "from 21:00",
    )
    print(f"{'':<23}{'calls':>7}{'failed':>8}{'percent':>9}")
    for (a, b), (calls, bad) in sorted(table.items()):
        name = f"{a:<10}{b:<13}"
        print(f"{name}{calls:>7}{bad:>8}{bad / calls:>9.0%}")
