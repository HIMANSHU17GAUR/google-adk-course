"""A harmless new column, and suddenly every guest waits.

python lock_trap.py
"""

import threading
import time
from statistics import median

import psycopg
from hotel import URL, connect, new_table
from servers import Hotel

ADD = "ALTER TABLE guests ADD COLUMN IF NOT EXISTS phone TEXT"


def report(seconds=2):
    """Somebody reads the table for a long time. Normal work."""
    with psycopg.connect(URL) as db:
        db.execute("SELECT COUNT(*) FROM guests")
        time.sleep(seconds)  # the transaction is still open


def simply(db):
    db.execute(ADD)
    return 1


def politely(db):
    """Do not stand in the line for long. Try again later."""
    db.execute("SET lock_timeout = '50ms'")
    for tries in range(1, 100):
        try:
            db.execute(ADD)
            return tries
        except psycopg.errors.LockNotAvailable:
            time.sleep(0.3)


def one_round(change):
    new_table()
    hotel = Hotel()
    time.sleep(0.5)
    reader = threading.Thread(target=report)
    reader.start()
    time.sleep(0.2)
    hotel.news()
    with connect() as db:
        start = time.perf_counter()
        tries = change(db)
        took = time.perf_counter() - start
    guests, _ = hotel.news()
    reader.join()
    hotel.close()
    return took, tries, guests


def main():
    print("a report reads for 2 seconds. We add a column.")
    print("3 rounds each, the middle one")
    print(
        "the way             ready after   tries   guests served"
    )
    for name, change in (
        ("simply", simply),
        ("with lock_timeout", politely),
    ):
        rounds = [one_round(change) for _ in range(3)]
        took, tries, guests = map(median, zip(*rounds))
        print(f"{name:<20}{took:>9.1f} s{tries:>8}{guests:>16}")


if __name__ == "__main__":
    main()
