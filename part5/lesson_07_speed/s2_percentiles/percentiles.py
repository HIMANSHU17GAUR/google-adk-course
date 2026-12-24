"""The average, the middle, and the slow end of many answers."""

import math


def percentile(times, percent):
    """The time that so many percent of the guests did not pass.

    Sort all times, and count from the fastest one.
    """
    place = math.ceil(len(times) * percent / 100)
    return sorted(times)[place - 1]


def average(times):
    return sum(times) / len(times)


def summary(times):
    parts = [f"average {average(times):.1f}"]
    for percent in (50, 95, 99):
        time = percentile(times, percent)
        parts.append(f"p{percent} {time:.1f}")
    parts.append(f"slowest {max(times):.1f}")
    return "   ".join(parts)


def picture(times):
    """One line for each second, one mark for 3 answers."""
    for second in range(int(min(times)), int(max(times)) + 1):
        count = sum(int(t) == second for t in times)
        marks = "  " + "#" * math.ceil(count / 3)
        line = f"{second:>3} to {second + 1:<3}{count:>4}{marks}"
        print(line.rstrip())
