"""Somebody deletes all chats by mistake. Does the replica help?

python replica.py
Run replica.sh and restore_test.py first.
"""

import subprocess
import time

import psycopg

from fill import fill
from pg import fresh, url

MAIN = url("s10")
REPLICA = MAIN.replace("55606", "55607")
COUNT = "SELECT count(*) FROM sessions"


def chats(place):
    with psycopg.connect(place) as db:
        return db.execute(COUNT).fetchone()[0]


def wait_for(place, number):
    """Asks again and again, until the number is right."""
    start = time.perf_counter()
    with psycopg.connect(place, autocommit=True) as db:
        while db.execute(COUNT).fetchone()[0] != number:
            time.sleep(0.001)
    return (time.perf_counter() - start) * 1000


def try_to_delete(place):
    try:
        with psycopg.connect(place) as db:
            db.execute("DELETE FROM sessions")
    except psycopg.Error as problem:
        return str(problem)


def show(text):
    print(f"{text:34}{chats(MAIN):8}{chats(REPLICA):9}")


if __name__ == "__main__":
    fill("s10")
    backup = ["pg_dump", "-Fc", "-f", "night.dump", MAIN]
    subprocess.run(backup, check=True)
    time.sleep(2)  # the replica reads what is new
    print(f"{'chats in':34}{'main':>8}{'replica':>9}")
    show("after the nightly backup")
    print("writing on the replica:", try_to_delete(REPLICA))
    with psycopg.connect(MAIN) as db:
        db.execute("DELETE FROM sessions")  # a WHERE is missing
    ms = wait_for(REPLICA, 0)
    show(f"DELETE on main, {ms:.0f} ms later")
    new = fresh("s10_saved")
    restore = ["pg_restore", "-d", new, "night.dump"]
    subprocess.run(restore, check=True)
    print(f"{'restored from the backup':34}{chats(new):8}")
