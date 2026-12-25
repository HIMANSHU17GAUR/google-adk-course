"""The calendar of one year with StayDesk.

python year.py          the year       python year.py 2   February
"""

import sys
from calendar import month_abbr, month_name

from jobs import DATES, JOBS


def jobs_of(month):
    return [job for job in JOBS if month in job[1]]


def hours(month):
    return sum(job[2] for job in jobs_of(month)) / 60


def year():
    total = sum(map(hours, range(1, 13)))
    print(f"StayDesk in 2027, a plan: about {total:.0f} hours")
    for month in range(1, 13):
        jobs = ", ".join(job[0] for job in jobs_of(month))
        name = month_abbr[month]
        print(f"{name} {hours(month):4.1f} h  {jobs}")


def one_month(month):
    print(f"{month_name[month]} 2027")
    print(f"{'job':<13}{'minutes':>7}  {'who':<9}proof")
    for name, _, minutes, who, proof in jobs_of(month):
        print(f"{name:<13}{minutes:>7}  {who:<9}{proof}")
    print(DATES.get(month, ""))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        one_month(int(sys.argv[1]))
    else:
        year()
