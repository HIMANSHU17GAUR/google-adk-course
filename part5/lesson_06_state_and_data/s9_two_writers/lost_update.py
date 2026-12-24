"""Two clerks book a room at the same moment. 5 rooms are free.

python lost_update.py careless | lock | one_step | strict
"""

import sys
import threading
import time

import psycopg

from pg import fresh, url

READ = "SELECT free FROM stock WHERE room = 'garden-double'"
WRITE = "UPDATE stock SET free = %s WHERE room = 'garden-double'"
ONE_STEP = """
UPDATE stock SET free = free - 1
WHERE room = 'garden-double' AND free > 0 RETURNING free"""
begin = time.perf_counter()


def tell(name, text):
    print(f"{time.perf_counter() - begin:4.1f} s  {name}: {text}")


def book(name, way):
    """One clerk, one connection, one transaction."""
    with psycopg.connect(url("s9")) as db:
        if way == "strict":
            level = psycopg.IsolationLevel.REPEATABLE_READ
            db.isolation_level = level
        if way == "one_step":
            free = db.execute(ONE_STEP).fetchone()[0]
            time.sleep(0.5)  # busy, before the commit
            tell(name, f"free = free - 1, now {free}")
            return
        ask = READ + " FOR UPDATE" if way == "lock" else READ
        free = db.execute(ask).fetchone()[0]
        tell(name, f"reads free = {free}")
        time.sleep(0.5)  # the clerk thinks
        db.execute(WRITE, [free - 1])
        tell(name, f"writes free = {free - 1}")


def clerk(name, way):
    """Tries again when PostgreSQL says: this was not safe."""
    try:
        book(name, way)
    except psycopg.errors.SerializationFailure as problem:
        tell(name, "ERROR " + str(problem))
        clerk(name, way)


if __name__ == "__main__":
    way = sys.argv[1]
    with psycopg.connect(fresh("s9")) as db:
        db.execute("CREATE TABLE stock (room TEXT, free INT)")
        db.execute(
            "INSERT INTO stock VALUES ('garden-double', 5)"
        )
    begin = time.perf_counter()
    clerks = [
        threading.Thread(target=clerk, args=[name, way])
        for name in ("Meera", "Arjun")
    ]
    for one in clerks:
        one.start()
        time.sleep(0.1)
    for one in clerks:
        one.join()
    with psycopg.connect(url("s9")) as db:
        free = db.execute(READ).fetchone()[0]
    print(f"{way}: 2 bookings, {free} of 5 rooms are still free")
