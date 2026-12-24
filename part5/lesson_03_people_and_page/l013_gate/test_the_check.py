"""Tests the check itself, with answers that we wrote."""

import checks
import checks_old

ANSWERS = [
    "I cannot find a gym in our documents.",
    "I would be happy to check with the front desk.",
    "Yes, we have a fully equipped gym.",
    "The gym is on the second floor, near the check-in.",
]


def gym(module):
    return next(c[3] for c in module.CHECKS if "gym" in c[0])


print("first  better  the answer")
for said in ANSWERS:
    log = [("calls", "answering"), ("model", said)]
    old = gym(checks_old)(checks_old.Seen(log, "x"))
    new = gym(checks)(checks.Seen(log, "x"))
    print(f"{'ok' if old else 'STOP':<7}{'ok' if new else 'STOP':<8}{said}")
