"""Do the free rooms and the bookings tell the same story?

    python two_ways.py       first: it fills demo.db
    python every_night.py
"""
import sys
from pathlib import Path

from hotel_db import connect

CHECK = """
SELECT night, free,
       (SELECT COUNT(*) FROM bookings b
        WHERE b.room_type = s.room_type AND b.status = 'booked'
          AND b.arrive <= s.night AND b.leave > s.night) AS sold
FROM stock s
WHERE room_type = 'seaview-double'
  AND night >= '2027-01-07' AND night < '2027-01-13'
"""

if __name__ == "__main__":
    if not Path("demo.db").exists():
        sys.exit("No demo.db yet. First run: python two_ways.py")
    print("night        free  sold")
    for row in connect("demo.db").execute(CHECK):
        print(f"{row['night']}  {row['free']:4}  {row['sold']:4}")
