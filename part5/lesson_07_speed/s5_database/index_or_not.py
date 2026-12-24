"""An index exists. Does the database really use it?"""

from db import connect, middle_ms

SEARCHES = [
    ("one guest", "SELECT * FROM bookings WHERE guest = 777"),
    ("one day", "SELECT * FROM bookings"
                " WHERE arrive = '2026-01-05'"),
    ("almost all days", "SELECT * FROM bookings"
                        " WHERE arrive > '2024-02-01'"),
    ("one email", "SELECT * FROM guests"
                  " WHERE email = 'asha@example.com'"),
    ("email in small letters",
     "SELECT * FROM guests"
     " WHERE lower(email) = 'asha@example.com'"),
]


def way(db, search):
    """The step of the plan that reads the table."""
    plan = db.execute("EXPLAIN (COSTS OFF) " + search).fetchall()
    steps = [row["QUERY PLAN"] for row in plan]
    return next(s for s in steps if "Scan" in s).split(" on ")[0]


with connect() as db:
    for name in ("guest", "arrive"):
        db.execute(f"CREATE INDEX IF NOT EXISTS by_{name}"
                   f" ON bookings ({name})")
    print("there is an index on guest, on arrive, and on email")
    print("search                     rows      ms   the way")
    for title, search in SEARCHES:
        rows = db.execute(search).fetchall()
        ms = middle_ms(lambda: db.execute(search).fetchall())
        print(f"{title:<24}{len(rows):>7,}{ms:>8.1f}   ", end="")
        print(way(db, search))
