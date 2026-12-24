"""Adds one booking, or lists them all. Without a model.

python bookings.py add Asha
python bookings.py
"""

import os
import sys
from pathlib import Path

from staydesk.hotel_db import connect, create
from staydesk.tools import write_booking

path = os.getenv("STAYDESK_DB", "staydesk.db")
if not Path(path).exists():
    create(path).close()
db = connect(path)
if "add" in sys.argv:
    name = sys.argv[-1]
    stay = "garden-double", "2027-01-08", "2027-01-10"
    print(
        write_booking(db, name, *stay, name, f"{name}@example.com")
    )
rows = db.execute(
    "SELECT b.id, g.name FROM bookings b"
    " JOIN guests g ON g.id = b.guest"
).fetchall()
print("bookings:", [tuple(row) for row in rows])
