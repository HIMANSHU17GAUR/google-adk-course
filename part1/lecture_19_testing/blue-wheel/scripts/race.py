"""The last bike, and two customers at nearly the same time: python -m scripts.race 50"""

import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from random import random

DB = "file:bikes?mode=memory&cache=shared"


def two_steps(db) -> bool:
    """First look, then take. Between these two lines, there's a tiny moment."""
    free = db.execute("SELECT free FROM bikes").fetchone()[0]
    if free < 1:
        return False
    db.execute("UPDATE bikes SET free = 0")
    return True


def one_step(db) -> bool:
    """Look and take in one step. There's no moment in between."""
    return db.execute("UPDATE bikes SET free = 0 WHERE free = 1").rowcount == 1


def customer(take) -> bool:
    db = sqlite3.connect(DB, uri=True, isolation_level=None, timeout=5)
    db.execute("PRAGMA read_uncommitted = 1")
    time.sleep(random() / 30)  # one of them comes a little earlier
    try:
        return take(db)
    except sqlite3.OperationalError:  # the other one was quicker
        return False
    finally:
        db.close()


def main(rounds: int):
    keep = sqlite3.connect(DB, uri=True, isolation_level=None)
    keep.execute("CREATE TABLE bikes (free INTEGER)")
    keep.execute("INSERT INTO bikes VALUES (1)")
    with ThreadPoolExecutor(2) as two:
        for take in (two_steps, one_step):
            twice = 0
            for _ in range(rounds):
                keep.execute("UPDATE bikes SET free = 1")
                twice += sum(two.map(customer, [take, take])) == 2
            print(f"{take.__name__}: {rounds:,} rounds, the same bike for two people: {twice}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50)
