"""Why a guest needs a fixed number, and not a dice.

python sticky.py        calculated with 1,000 guests, no server
"""

import random

from splitter import number_of

GUESTS = [f"guest-{n}" for n in range(1000)]
MESSAGES = 6
random.seed(1)


def both(versions):
    """Did this guest meet the old and the new version?"""
    return len(set(versions)) == 2


def by_dice(guest, share):
    """A new decision for each message."""
    return [
        random.random() * 100 < share for _ in range(MESSAGES)
    ]


def by_number(guest, share):
    return [number_of(guest) < share for _ in range(MESSAGES)]


def main():
    print(f"1,000 guests, each writes {MESSAGES} messages")
    print("who met both versions in one chat?")
    print("new version gets   with a dice   with a fixed number")
    for share in (5, 50):
        dice = sum(both(by_dice(g, share)) for g in GUESTS)
        fixed = sum(both(by_number(g, share)) for g in GUESTS)
        print(f"{share:>14} %{dice:>14}{fixed:>22}")
    first = {g for g in GUESTS if number_of(g) < 5}
    later = {g for g in GUESTS if number_of(g) < 50}
    print(f"in the first 5 %: {len(first)} guests. ", end="")
    print(f"Still new at 50 %: {len(first & later)}")


if __name__ == "__main__":
    main()
