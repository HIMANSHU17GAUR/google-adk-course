"""Three alerts look at the same answers, minute by minute.

naive  more than 1 % bad in the last 5 minutes
fast   burn 14.4 in the last hour, and in the last 5 minutes
slow   burn 6 in the last 6 hours, and in the last 30 minutes
"""

from collections import Counter
from datetime import datetime

PART = 0.005  # we promise 99.5 %, so 0.5 % may be bad
RULES = {  # name: (the limit, the windows in minutes)
    "naive": (0.01, [5]),
    "fast": (14.4 * PART, [60, 5]),
    "slow": (6 * PART, [360, 30]),
}
PAUSE = 30  # a new alarm needs 30 quiet minutes before it


def minute(line):
    at = datetime.fromisoformat(line["time"])
    return at.hour * 60 + at.minute


def count(lines):
    """Good: the guest got an answer, and no tool has failed."""
    asked, bad = Counter(), Counter()
    for line in lines:
        asked[minute(line)] += line["message"] == "answer"
        bad[minute(line)] += line["outcome"] == "error"
    return asked, bad


def rate(asked, bad, now, window):
    """Which part was bad in the last minutes?"""
    minutes = range(now - window + 1, now + 1)
    total = sum(asked[m] for m in minutes)
    return sum(bad[m] for m in minutes) / max(total, 1)


def alarms(asked, bad, rule):
    """[(starts, stops), ...]; short breaks do not count."""
    limit, windows = RULES[rule]
    found = []
    for now in range(18 * 60, 24 * 60):
        rates = [rate(asked, bad, now, w) for w in windows]
        if min(rates) <= limit:
            continue
        if found and now - found[-1][1] <= PAUSE:
            found[-1][1] = now  # still the same alarm
        else:
            found.append([now, now])
    return found


def clock(now):
    return f"{now // 60}:{now % 60:02}"
