"""Numbers from the logs, one row for each hour.

python by_hour.py               both hotels
python by_hour.py garden        only one hotel
"""

import json
import sys
from collections import defaultdict
from math import ceil

from evening import FILE


def percentile(values, percent):
    """p95: 95 of 100 values are not higher than this one."""
    ordered = sorted(values)
    return ordered[ceil(len(ordered) * percent / 100) - 1]


def read(hotel=None):
    """{hour: the log lines of this hour}"""
    hours = defaultdict(list)
    for text in open(FILE):
        line = json.loads(text)
        if hotel in (None, line["hotel"]):
            hours[line["time"][11:13]].append(line)
    return dict(sorted(hours.items()))


def numbers(lines):
    """One row of the table, from many log lines."""
    answers = [x for x in lines if x["message"] == "answer"]
    tools = [x for x in lines if "tool" in x]
    times = [x["ms"] / 1000 for x in answers]
    return {
        "requests": len(answers),
        "errors": sum(x["outcome"] == "error" for x in answers),
        "p50 s": percentile(times, 50),
        "p95 s": percentile(times, 95),
        "tool calls": len(tools),
        "failed": sum(x["outcome"] == "error" for x in tools),
        "handovers": sum(x["tool"] == "hand_over" for x in tools),
    }


def show(hours):
    first = True
    for hour, lines in hours.items():
        row = numbers(lines)
        if first:
            print("hour" + "".join(f"{key:>11}" for key in row))
            first = False
        cells = (
            f"{v:>11.1f}" if isinstance(v, float) else f"{v:>11,}"
            for v in row.values()
        )
        print(f"{hour:<4}" + "".join(cells))


if __name__ == "__main__":
    hotel = sys.argv[1] if len(sys.argv) > 1 else None
    print(f"generated data; hotel: {hotel or 'both'}")
    show(read(hotel))
