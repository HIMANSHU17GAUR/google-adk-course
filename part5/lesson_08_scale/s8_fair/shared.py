"""Two copies of StayDesk, two memories: is the limit still 5?

A bucket in the database is the same one for every copy.
"""

import os

import psycopg
from bucket import Buckets

DB = os.getenv(
    "DB",
    "host=127.0.0.1 port=55808 dbname=staydesk user=staydesk",
)
SIZE, PER_SECOND = 5, 0.5
FULL_NOW = (
    f"least({SIZE}, b.tokens + {PER_SECOND} *"
    " extract(epoch FROM clock_timestamp() - b.at))"
)
TAKE = f"""
INSERT INTO buckets AS b
VALUES (%s, {SIZE} - 1, clock_timestamp())
ON CONFLICT (guest) DO UPDATE
SET tokens = {FULL_NOW} - 1, at = clock_timestamp()
WHERE {FULL_NOW} >= 1
RETURNING tokens"""


class SharedBuckets:
    """The same promise as Buckets, in one SQL statement."""

    def __init__(self, db):
        self.db = db

    def allow(self, guest):
        return (
            self.db.execute(TAKE, [guest]).fetchone() is not None
        )


def fresh(db):
    db.execute("SET client_min_messages = warning")
    db.execute("DROP TABLE IF EXISTS buckets")
    db.execute(
        "CREATE TABLE buckets (guest text PRIMARY KEY,"
        " tokens float NOT NULL, at timestamptz NOT NULL)"
    )


def allowed(copies):
    """100 messages; the load balancer changes the copy."""
    return sum(
        copies[n % len(copies)].allow("robot") for n in range(100)
    )


def main():
    print("One guest, 100 messages at once, the limit is 5")
    print("copies   bucket in memory   bucket in the database")
    with psycopg.connect(DB, autocommit=True) as db:
        for number in (1, 2, 4):
            fresh(db)
            memory = [Buckets() for _ in range(number)]
            shared = [SharedBuckets(db) for _ in range(number)]
            print(
                f"{number:>6}{allowed(memory):>19}"
                f"{allowed(shared):>25}"
            )


if __name__ == "__main__":
    main()
