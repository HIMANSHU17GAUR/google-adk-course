"""One evening can be luck. So we look at 20 other evenings.

First 20 evenings with the big problem of the Garden, then 20
evenings where nothing is wrong. How long do the alerts need, and
how often do they ring for nothing?
"""

from alerts import RULES, alarms, count
from evening import SECRET, evening
from one_evening import START, only_garden_rooms
from week import QUIET

SEEDS = range(20)


def everything(lines):
    return lines


WHAT = {
    "all answers": everything,
    "Garden, check_rooms": only_garden_rooms,
}


def delays(choose, rule):
    """Minutes until the first new alarm after 21:10, sorted."""
    found = []
    for seed in SEEDS:
        lines = list(choose(evening(seed, SECRET)))
        rings = alarms(*count(lines), rule)
        found.append(
            min(a - START for a, _ in rings if a >= START)
        )
    return sorted(found)


def false_alarms(choose, rule):
    """How many alarms are there on the quiet evenings?"""
    return sum(
        len(alarms(*count(list(choose(evening(s, QUIET)))), rule))
        for s in SEEDS
    )


if __name__ == "__main__":
    print("generated data; 20 bad and 20 quiet evenings")
    print("minutes until the alert rings (bad evenings),")
    print("and all false alarms (quiet evenings)")
    print(f"{'':<28}{'best':>5}{'middle':>8}{'worst':>7}  false")
    for what, choose in WHAT.items():
        for rule in ("fast", "slow"):
            d = delays(choose, rule)
            cells = f"{d[0]:>5}{d[len(d) // 2]:>8}{d[-1]:>7}"
            false = false_alarms(choose, rule)
            print(f"{what:<22}{rule:<6}{cells}{false:>7}")
    naive = false_alarms(everything, "naive")
    print(f"{'all answers':<22}{'naive':<26}{naive:>7}")
