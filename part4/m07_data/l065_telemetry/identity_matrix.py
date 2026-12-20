"""Test identity rules like any other code: a table of who,
what, on which resource, and the answer we expect. No model
involved; it runs in a second, on every change.

    python identity_matrix.py
"""
from backoffice import access, authz

CASES = [   # user, permission or Cedar action, target, expect
    ("arjun", "refunds.create", None, True),
    ("meera", "refunds.create", None, False),
    ("arjun", "customers.list", None, False),
    ("priya", "customers.list", None, True),
    ("mallory", "orders.read", None, False),
    ("arjun", "refund", ("Order", "A-1001", 500), True),
    ("arjun", "refund", ("Order", "D-5005", 500), False),
    ("arjun", "refund", ("Order", "A-1001", 2500), False),
    ("priya", "refund", ("Order", "D-5005", 6500), True),
    ("meera", "read_customer", ("Customer", "C-01", 0), True),
    ("meera", "read_customer", ("Customer", "C-02", 0), False),
]


def decide(user, what, target):
    if target is None:                       # RBAC, access.py
        return access.denied(user, what) is None
    kind, key, amount = target               # Cedar
    ok, _ = authz.check(user, what, kind, key,
                        amount=amount, hour=14)
    return ok


if __name__ == "__main__":
    failed = 0
    for user, what, target, expect in CASES:
        got = decide(user, what, target)
        failed += got != expect
        on = f"{target[1]} Rs {target[2]}" if target else ""
        print(f"{'PASS' if got == expect else 'FAIL'}  "
              f"{user:<8}{what:<16}{on:<16}"
              f"{'allow' if got else 'deny'}")
    print(f"\n{len(CASES) - failed} of {len(CASES)} as expected")
