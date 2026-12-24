"""One canary is one throw of the dice. So: 10,000 canaries.

python many_times.py      calculated, no server
"""

import random

from release import GUESTS, what_now

RELEASES = 10_000
ENDS = (
    "stopped at 5 %",
    "stopped at 50 %",
    "stopped at 100 %",
    "not finished",
    "100 %, no alarm",
)
random.seed(1)


def release(error):
    """Our rule, and new guests. Where does the canary end?"""
    share, good, bad = 5, 0, 0
    for _ in range(GUESTS):
        if random.random() * 100 >= share:
            continue  # this guest gets the old version
        if random.random() < error:
            bad += 1
        else:
            good += 1
        after = what_now(share, good, bad)
        if after == 0:
            return f"stopped at {share} %", bad
        if after != share:
            share, good = after, 0
    return ENDS[4] if share == 100 else ENDS[3], bad


def main():
    errors = (0.08, 0.01)
    runs = [[release(e) for _ in range(RELEASES)] for e in errors]
    print(f"{RELEASES:,} canaries with {GUESTS:,} guests each")
    print("the new version has an error of      8 %      1 %")
    for end in ENDS:
        print(f"{end:<31}", end="")
        for run in runs:
            share = sum(e == end for e, _ in run) / RELEASES
            print(f"{share:>9.1%}", end="")
        print()
    print(f"{'guests with an error, average':<31}", end="")
    for run in runs:
        print(
            f"{sum(b for _, b in run) / RELEASES:>9.1f}", end=""
        )
    print()


if __name__ == "__main__":
    main()
