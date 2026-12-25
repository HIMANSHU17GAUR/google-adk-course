"""How often is the whole thing there?

A chain works only when every part works. So we multiply.
Two in parallel fail only when both fail at the same time.
"""

from math import prod

MINUTES = 30 * 24 * 60  # one month


def chain(*parts):
    """All of them are needed."""
    return prod(parts)


def either(*parts):
    """One is enough. Only true if they fail independently!"""
    return 1 - prod(1 - part for part in parts)


def show(name, part):
    minutes = MINUTES * (1 - part)
    print(f"{name:<44}{part:>10.4%}{minutes:>10.1f}")


if __name__ == "__main__":
    one = 0.999  # an example: every part has 99.9 percent
    print(f"{'calculated, for one month':<49}works min. down")
    show("one part", one)
    for count in 2, 3, 5, 10:
        show(f"a chain of {count} parts", chain(*[one] * count))
    two = either(one, one)
    show("two in parallel", two)
    show("a chain of 5, one of them doubled", one**4 * two)
    show("two in parallel, in a region of 99.95 %", 0.9995 * two)
