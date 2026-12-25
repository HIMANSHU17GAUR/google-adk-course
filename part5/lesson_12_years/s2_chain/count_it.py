"""Do not believe the formula: throw dice, minute by minute."""

import random

from chain import chain, either

MONTHS = 30  # about 1.3 million minutes
MINUTES = MONTHS * 30 * 24 * 60
random.seed(12)


def ill(part=0.999):
    return random.random() > part


stories = {"chain": 0, "two": 0, "same": 0}
for _ in range(MINUTES):
    stories["chain"] += any([ill() for _ in range(5)])
    stories["two"] += ill() and ill()
    region = ill(0.9995)  # when it falls, both copies fall
    stories["same"] += region or (ill() and ill())

two = either(0.999, 0.999)
RIGHT = {
    "chain": ("a chain of 5 parts", chain(*[0.999] * 5)),
    "two": ("two in parallel, independent", two),
    "same": ("two in parallel, in one region", 0.9995 * two),
}
print(f"{'minutes down in one month':<36}counted  calculated")
for key, (name, works) in RIGHT.items():
    counted = stories[key] / MONTHS
    calculated = 30 * 24 * 60 * (1 - works)
    print(f"{name:<36}{counted:>7.1f}{calculated:>12.1f}")
