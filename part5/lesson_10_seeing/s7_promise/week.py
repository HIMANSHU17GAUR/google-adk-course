"""Seven evenings. On two of them, something is really wrong.

Friday: from 21:10, 6 of 10 searches in the Garden fail (a fire).
Saturday: from 19:00, 3 of 10 of them fail (a slow leak).
"""

from alerts import PART, RULES, alarms, count
from evening import SECRET, evening

QUIET = ("24:00", 0)
LEAK = ("19:00", 0.3)
DAYS = {
    "Monday": QUIET,
    "Tuesday": QUIET,
    "Wednesday": QUIET,
    "Thursday": QUIET,
    "Friday": SECRET,
    "Saturday": LEAK,
    "Sunday": QUIET,
}
BUDGET = 120_000 * PART  # bad answers that we allow in 30 days


def look(seed, secret):
    """How often each alert starts, and the used budget."""
    asked, bad = count(evening(seed, secret))
    rings = [len(alarms(asked, bad, rule)) for rule in RULES]
    return rings, bad.total() / BUDGET


if __name__ == "__main__":
    print("generated data; how often does each alert start?")
    print(f"{'':<12}" + "".join(f"{r:>7}" for r in RULES), end="")
    print("   budget of 30 days used")
    false = [0, 0, 0]
    for seed, (day, secret) in enumerate(DAYS.items()):
        rings, used = look(seed, secret)
        if secret == QUIET:
            false = [a + b for a, b in zip(false, rings)]
        cells = "".join(f"{x or '-':>7}" for x in rings)
        print(f"{day:<12}{cells}{used:>10.1%}")
    cells = "".join(f"{x:>7}" for x in false)
    print(f"{'false':<12}{cells}     (on the five quiet days)")
