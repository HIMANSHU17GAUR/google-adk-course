"""Five wrong rows. The database should refuse every one."""
import sqlite3

from hotel_db import create

ROOM, FRI, SUN = "seaview-double", "2027-01-08", "2027-01-10"
STAY = (ROOM, FRI, SUN, 1_300_000)
BOOK = "INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?)"
WRONG = {
    "leaves before arriving": (BOOK, (
        "SD-2", "r2", 1, ROOM, SUN, FRI, 1, "booked")),
    "a guest who does not exist": (BOOK, (
        "SD-3", "r3", 99, *STAY, "booked")),
    "the same request twice": (BOOK, (
        "SD-4", "r1", 1, *STAY, "booked")),
    "a status we never defined": (BOOK, (
        "SD-5", "r5", 1, *STAY, "maybe")),
    "minus one free room": (
        "UPDATE stock SET free = -1 WHERE night = ?", (FRI,)),
}

if __name__ == "__main__":
    db = create("demo.db")
    db.execute("INSERT INTO guests VALUES (?,?,?)",
               (1, "Asha", "asha@example.com"))
    db.execute(BOOK, ("SD-1", "r1", 1, *STAY, "booked"))
    for name, (sql, values) in WRONG.items():
        try:
            db.execute(sql, values)
            print(f"ACCEPTED  {name}")
        except sqlite3.IntegrityError as error:
            print(f"refused   {name:28}{str(error)[:36]}")
