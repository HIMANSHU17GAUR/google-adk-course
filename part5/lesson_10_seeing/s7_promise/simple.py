"""The simplest useful alert, for a small hotel.

It rings if one tool fails 5 times in 10 minutes in one hotel.
Every pair of hotel and tool has its own count.
"""

from collections import Counter, defaultdict

from alerts import clock, minute
from evening import evening
from week import DAYS

WINDOW, LIMIT = 10, 5
FIRST, LAST = 18 * 60, 24 * 60


def failures(lines):
    """{(hotel, tool): {minute: failures}}"""
    found = defaultdict(Counter)
    for line in lines:
        if "tool" in line and line["outcome"] == "error":
            found[line["hotel"], line["tool"]][minute(line)] += 1
    return found


def rings(failed, limit=LIMIT):
    """The first minute with too many failures, or None."""
    for now in range(FIRST, LAST):
        last_minutes = range(now - WINDOW + 1, now + 1)
        if sum(failed[m] for m in last_minutes) >= limit:
            return now
    return None


if __name__ == "__main__":
    print(f"generated data; {LIMIT} failures in {WINDOW} minutes")
    for seed, (day, secret) in enumerate(DAYS.items()):
        pairs = failures(evening(seed, secret))
        found = [
            f"{clock(now)} {hotel} {tool}"
            for (hotel, tool), failed in sorted(pairs.items())
            if (now := rings(failed)) is not None
        ]
        print(f"{day:<12}{', '.join(found) or '-'}")
