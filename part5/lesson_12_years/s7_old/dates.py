"""What in StayDesk has an end date? The next one comes first.

python dates.py               today
python dates.py 2027-03-01    how will it look on this day?
"""

import re
import sys
from datetime import date
from pathlib import Path

BOX = Path("../final")
NAMES = re.compile(r"gemini-[a-z0-9.-]*[a-z0-9]|python:3\.\d+")
FILES = "*.py", "Dockerfile", "*.yaml"
EARLY = 90  # days: enough to test the next one in peace
ENDS = {  # read on 25 December 2026. Look again each quarter!
    "gemini-3.5-flash": date(2027, 5, 19),
    "gemini-embedding-001": date(2028, 5, 20),
    "python:3.13": date(2029, 10, 1),
}


def names_in(folder):
    """Which models and images do we name, and where?"""
    found = {}
    for form in FILES:
        for path in sorted(folder.rglob(form)):
            for name in NAMES.findall(path.read_text()):
                found.setdefault(name, set()).add(path.name)
    return found


def days_left(name, today):
    """A name without a date is as bad as a date tomorrow."""
    return (ENDS[name] - today).days if name in ENDS else 0


def main(today):
    found = names_in(BOX)
    hurry = False
    print(f"{today}: what ends, and where do we name it?")
    for name in sorted(found, key=lambda n: days_left(n, today)):
        days = days_left(name, today)
        note = "" if days >= EARLY else "  HURRY"
        note = note if name in ENDS else "  NO DATE"
        hurry = hurry or bool(note)
        where = ", ".join(sorted(found[name]))
        print(f"{name:<21}{days:>5} days{note:<9}  {where}")
    return hurry  # True: the build with this check is red


if __name__ == "__main__":
    given = sys.argv[1:]
    day = date.fromisoformat(given[0]) if given else date.today()
    sys.exit(main(day))
