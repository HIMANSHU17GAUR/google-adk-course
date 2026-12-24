"""The two steps of our runbook, tried once with PostgreSQL.

A job changes prices, and forgets to say "commit". A guest wants
to book. Who blocks her, and how do we stop it?
Needs the database of this folder: bash ../pg.sh start
"""

import threading
import time

import psycopg

DB = "host=127.0.0.1 port=55830 user=owner dbname=staydesk"
TABLE = """DROP TABLE IF EXISTS prices;
CREATE TABLE prices (hotel text, price int, free int);
INSERT INTO prices VALUES ('garden', 4200, 5);"""
WHO = """
SELECT job.pid, job.application_name, job.state,
       now() - job.xact_start AS since
  FROM pg_stat_activity AS guest
  JOIN pg_stat_activity AS job
    ON job.pid = ANY (pg_blocking_pids(guest.pid))"""
JOB = "UPDATE prices SET price = 4300"
BOOK = "UPDATE prices SET free = free - 1 RETURNING price"


def book(end):
    """The guest. She waits as long as the row is locked."""
    with psycopg.connect(DB, application_name="agent") as db:
        end["price"] = db.execute(BOOK).fetchone()[0]


if __name__ == "__main__":
    look = psycopg.connect(DB, autocommit=True)
    look.execute(TABLE)
    job = psycopg.connect(DB, application_name="garden_prices")
    job.execute(JOB)  # and no commit
    end = {}
    guest = threading.Thread(target=book, args=(end,))
    guest.start()
    time.sleep(1)
    pid, name, state, since = look.execute(WHO).fetchone()
    print("who blocks the guest?")
    print(f"  {name}, {state}, since {since.seconds} s")
    for step in ("pg_cancel_backend", "pg_terminate_backend"):
        look.execute(f"SELECT {step}(%s)", (pid,))
        guest.join(timeout=1)
        waits = guest.is_alive()
        print(f"{step:<22}", end="")
        print("she still waits" if waits else "she has her room")
    print("the price of the room:", end["price"])
