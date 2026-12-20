"""Ask the Cedar policy engine about eleven requests, and
show which policy decided each one.

    python cedar_demo.py
"""
from backoffice import authz

CASES = [
    ("arjun", "refund", "Order", "A-1001", 500, 14),
    ("arjun", "refund", "Order", "A-1001", 2500, 14),
    ("arjun", "refund", "Order", "D-5005", 500, 14),
    ("arjun", "refund", "Order", "A-1001", 500, 23),
    ("arjun", "refund", "Order", "C-4004", 500, 14),
    ("ravi.k", "refund", "Order", "B-3003", 850, 14),
    ("priya", "refund", "Order", "D-5005", 6500, 14),
    ("meera", "refund", "Order", "A-1001", 100, 14),
    ("meera", "read_customer", "Customer", "C-01", 0, 14),
    ("meera", "read_customer", "Customer", "C-02", 0, 14),
    ("arjun", "read_customer", "Customer", "C-02", 0, 14),
]

if __name__ == "__main__":
    print(f"{'who':<7}{'action':<14}{'on':<8}{'Rs':>6} "
          f"{'hour':>4}  decision  because")
    for user, action, kind, key, amount, hour in CASES:
        ok, why = authz.check(user, action, kind, key,
                              amount=amount, hour=hour)
        print(f"{user:<7}{action:<14}{key:<8}{amount:>6} "
              f"{hour:>4}  {'ALLOW' if ok else 'DENY ':<8}  "
              f"{', '.join(why) or '(no permit matched)'}")
