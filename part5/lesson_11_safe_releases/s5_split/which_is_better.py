"""Two versions, one question: which one books more rooms?

python which_is_better.py      calculated, and with a dice
"""

import random
from math import ceil

NOW = 0.30  # an example: 30 of 100 guests book a room
A_DAY = 130  # an example: guests a day in both hotels
SURE, SEE_IT = 1.96, 0.84  # 95 % sure, and we see 80 of 100
random.seed(1)


def guests_needed(old, new):
    """For each group. The usual formula for two shares."""
    spread = old * (1 - old) + new * (1 - new)
    return ceil((SURE + SEE_IT) ** 2 * spread / (new - old) ** 2)


def bookings(guests):
    return sum(random.random() < NOW for _ in range(guests))


def looks_better(guests, tests=5000):
    """The SAME version in both groups. Who seems to win?"""
    gap = guests * 0.05
    return (
        sum(
            abs(bookings(guests) - bookings(guests)) >= gap
            for _ in range(tests)
        )
        / tests
    )


def main():
    print("30 of 100 guests book today. How many guests to see")
    print("a better version?   in each group   days for both")
    for new in (0.45, 0.36, 0.33):
        need = guests_needed(NOW, new)
        days = ceil(2 * need / A_DAY)
        print(f"{new * 100:>9.0f} of 100{need:>18,}{days:>16}")
    print("\nThe same version in both groups. How often does one")
    print("group look better by 5 of 100?")
    for guests in (100, 1000):
        share = looks_better(guests)
        print(
            f"{guests:>9,} guests each{share:>13.0%} of the tests"
        )


if __name__ == "__main__":
    main()
