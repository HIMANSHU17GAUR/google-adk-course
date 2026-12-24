"""Who arrives on this day? The question is in arrivals.sql.

    python two_ways.py       first: it fills demo.db
    python arrivals.py 2027-01-08
"""
import sys
from pathlib import Path

from hotel_db import connect

if __name__ == "__main__":
    day = sys.argv[1] if sys.argv[1:] else "2027-01-08"
    if not Path("demo.db").exists():
        sys.exit("No demo.db yet. First run: python two_ways.py")
    db = connect("demo.db")
    question = Path("arrivals.sql").read_text()
    for row in db.execute(question, (day,)):   # the day fills the ?
        print(" | ".join(row))
