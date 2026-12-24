"""The same reason, for real: PostgreSQL and two programs.

The job changes the prices of the Garden. In the first try it
does everything in ONE transaction. In the second try it says
"commit" after each night. Meanwhile, the guests ask and book.
"""

import threading
import time

import psycopg

DB = "host=127.0.0.1 port=55830 user=owner dbname=staydesk"
NIGHTS = 30
TABLE = f"""DROP TABLE IF EXISTS rooms;
CREATE TABLE rooms (hotel text, night int, free int, price int);
INSERT INTO rooms SELECT h, n, 5, 4200
  FROM unnest(ARRAY['garden', 'seaview']) h,
       generate_series(1, {NIGHTS}) n;"""
PRICE = """UPDATE rooms SET price = price + 100
 WHERE hotel = 'garden' AND night = %s"""
LOOK = "SELECT free FROM rooms WHERE hotel = %s AND night = 8"
BOOK = """UPDATE rooms SET free = free - 1
 WHERE hotel = %s AND night = 8"""


def job(one_transaction, started):
    """30 nights, and 50 ms of other work for each of them."""
    with psycopg.connect(
        DB, autocommit=not one_transaction
    ) as db:
        for night in range(1, NIGHTS + 1):
            db.execute(PRICE, (night,))
            if night == 10:
                started.set()  # now the guests come
            time.sleep(0.05)


def try_it(db, sql, hotel):
    """Returns what happened, and how long it took."""
    begin = time.perf_counter()
    try:
        db.execute(sql, (hotel,))
        end = "ok"
    except psycopg.errors.LockNotAvailable as error:
        end = str(error).splitlines()[0]
    return end, (time.perf_counter() - begin) * 1000


def run(one_transaction):
    started = threading.Event()
    with psycopg.connect(DB, autocommit=True) as db:
        db.execute(TABLE)
        db.execute("SET lock_timeout = '500ms'")
        work = threading.Thread(
            target=job, args=(one_transaction, started)
        )
        work.start()
        started.wait()
        for name, sql, hotel in (
            ("look, garden", LOOK, "garden"),
            ("book, seaview", BOOK, "seaview"),
            ("book, garden", BOOK, "garden"),
        ):
            yield name, *try_it(db, sql, hotel)
        work.join()


if __name__ == "__main__":
    for one in (True, False):
        print(
            "the job makes", "ONE commit" if one else "30 commits"
        )
        for name, end, ms in run(one):
            print(f"  {name:<15}{ms:>5.0f} ms  {end}")
