"""The disk of the database dies. How much do we lose (RPO)?
How long until the next booking works again (RTO)?

python crash.py       no model, only our own small PostgreSQL
"""

import shutil
import threading
import time

import psycopg
from backups import DIARY, KEEP_DIARY, MAIN
from backups import copy, dump, from_diary, from_dump
from box import URL, crash, new_folder, start, stop

LIFE = 11.0  # the disk dies in second 11
TITLE = "the disk dies       guests bookings  seconds  the next"
TABLE = "CREATE TABLE bookings (id int PRIMARY KEY, made float)"
NEW = "INSERT INTO bookings VALUES (%s, %s)"


def guests(sold):
    """About 20 bookings a second. sold: the guest has a yes."""
    try:
        with psycopg.connect(URL, autocommit=True) as db:
            while True:
                row = len(sold) + 1, time.time()
                db.execute(NEW, row)
                sold.append(row)
                time.sleep(0.05)
    except psycopg.Error:
        pass  # the server is gone


def first_booking():
    """Tries until the database takes a booking again."""
    ask = "SELECT count(*), max(made) FROM bookings"
    while True:
        try:
            with psycopg.connect(URL) as db:
                found = db.execute(ask).fetchone()
                db.execute(NEW, (-1, 0))
            return found
        except psycopg.Error:
            time.sleep(0.05)


def one_story(every, backup, restore):
    shutil.rmtree(DIARY, ignore_errors=True)
    DIARY.mkdir(parents=True)
    new_folder(MAIN, KEEP_DIARY if backup is copy else "")
    start(MAIN)
    with psycopg.connect(URL) as db:
        db.execute(TABLE)
    sold, begin = [], time.time()
    threading.Thread(target=guests, args=(sold,)).start()
    for number in range(int(LIFE // every) + 1):
        time.sleep(max(0, begin + number * every - time.time()))
        backup()
    time.sleep(max(0, begin + LIFE - time.time()))
    crash(MAIN)
    dead = time.time()
    restore()
    kept, last = first_booking()
    again = time.time() - dead
    stop(MAIN)
    return len(sold), len(sold) - kept, dead - last, again


if __name__ == "__main__":
    print(TITLE)
    print("in second 11      with yes     lost     lost  booking")
    for name, *plan in (
        ("backup every 6 s", 6, dump, from_dump),
        ("backup every 2 s", 2, dump, from_dump),
        ("a copy + the diary", 60, copy, from_diary),
    ):
        yes, lost, rpo, rto = one_story(*plan)
        print(f"{name:<20}{yes:>6}{lost:>9}{rpo:>9.1f}", end="")
        print(f"  after {rto:.1f} s")
