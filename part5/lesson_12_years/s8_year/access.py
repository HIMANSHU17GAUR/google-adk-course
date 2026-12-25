"""Who may still come in? The access review of one quarter.

The people and the dates are made up.
python access.py      no model, no cloud
"""

from datetime import date

TODAY = date(2027, 1, 5)
TEAM = {"meera", "arjun", "nisha"}  # from the manager, today
UNUSED = 90  # days without one use
BIG = {"Owner", "Editor"}  # far more than one job needs

DOORS = [  # who, which door, last used (each door has a list)
    ("meera", "front desk", date(2027, 1, 5)),
    ("arjun", "front desk", date(2027, 1, 4)),
    ("kiran", "front desk", date(2026, 9, 30)),
    ("nisha", "Editor", date(2027, 1, 3)),
    ("kiran", "code on GitHub", date(2026, 9, 28)),
    ("staydesk", "Agent Platform User", date(2027, 1, 5)),
    ("old-test", "Agent Platform User", date(2026, 6, 12)),
]
PROGRAMS = {"staydesk", "old-test"}  # service accounts


def finding(who, door, used):
    """The first problem that we see, or nothing."""
    if who not in TEAM | PROGRAMS:
        return "HAS LEFT: take it away"
    if (TODAY - used).days > UNUSED:
        return "UNUSED: switch it off"
    if door in BIG:
        return "TOO MUCH: a smaller role"
    return "ok"


if __name__ == "__main__":
    print("made-up people, review of 5 January 2027")
    print(f"{'who':<10}{'door':<21}{'last used':<12}finding")
    for who, door, used in DOORS:
        note = finding(who, door, used)
        print(f"{who:<10}{door:<21}{used!s:<12}{note}")
