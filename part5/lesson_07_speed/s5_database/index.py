"""One search in 200,000 bookings, without and with an index."""

from db import connect, middle_ms

SEARCH = "SELECT * FROM bookings WHERE guest = %s"
ASHA = 777
MAKE = "CREATE INDEX by_guest ON bookings (guest)"


def plan(db):
    """How does the database look for it? And how long?"""
    lines = db.execute(
        "EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF) " + SEARCH,
        [ASHA],
    )
    for row in lines:
        print("  " + row["QUERY PLAN"])


def many(db):
    for guest in range(1, 201):
        db.execute(SEARCH, [guest]).fetchall()


def main():
    with connect() as db:
        db.execute("DROP INDEX IF EXISTS by_guest")
        for title in ("without an index", "with an index"):
            print(title)
            plan(db)
            took = middle_ms(lambda: many(db))
            print(f"  200 searches: {took:,.0f} ms")
            if title.startswith("without"):
                db.execute(MAKE)


if __name__ == "__main__":
    main()
