"""Two wrong rows that our tables accept, and one repair."""
import sqlite3

from hotel_db import create

TRY = {
    "free rooms: 'two'":
        "UPDATE stock SET free = 'two' WHERE night = '2027-01-08'",
    "arrive 'Friday', leave 'Sunday'":
        "INSERT INTO bookings VALUES ('SD-7', 'r7', 1,"
        " 'seaview-double', 'Friday', 'Sunday', 1, 'booked')",
    "the word 'two' in a STRICT table":
        "INSERT INTO strict_stock VALUES ('2027-01-08', 'two')",
}

if __name__ == "__main__":
    db = create("soft.db")
    db.execute("INSERT INTO guests VALUES (?,?,?)",
               (1, "Asha", "asha@example.com"))
    db.execute("CREATE TABLE strict_stock"
               " (night TEXT, free INTEGER) STRICT")
    for name, sql in TRY.items():
        try:
            db.execute(sql)
            print(f"ACCEPTED  {name}")
        except sqlite3.IntegrityError as error:
            print(f"refused   {name}")
            print(f"          {error}")
