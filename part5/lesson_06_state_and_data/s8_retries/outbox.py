"""A booking and its letter: both, or none. Even after a crash.

crash.py starts this file, and stops it at bad moments.
`die` ends the process at once, like a pulled plug.
"""

import os
import sys
from pathlib import Path

import psycopg

from pg import url

MAIL = Path("mailbox.txt")  # the mail company, outside of our db
TABLES = """
CREATE TABLE bookings (id TEXT PRIMARY KEY);
CREATE TABLE outbox (
  id     SERIAL PRIMARY KEY,
  letter TEXT NOT NULL,
  sent   TIMESTAMPTZ              -- empty: still to do
);"""
NEXT = """
SELECT id, letter FROM outbox WHERE sent IS NULL
ORDER BY id LIMIT 1
FOR UPDATE SKIP LOCKED"""


def send(number, letter):
    with MAIL.open("a") as mail:
        mail.write(f"{number} {letter}\n")


def book_then_send(die):
    """The careless way: first the booking, then the letter."""
    with psycopg.connect(url("s8")) as db:
        db.execute("INSERT INTO bookings VALUES ('SD-1001')")
    if die:
        os._exit(1)
    send(1, "Your booking SD-1001")


def book_with_outbox():
    """The booking and a note for the letter: one transaction."""
    with psycopg.connect(url("s8")) as db:
        db.execute("INSERT INTO bookings VALUES ('SD-1001')")
        db.execute(
            "INSERT INTO outbox (letter) VALUES (%s)",
            ["Your booking SD-1001"],
        )


def worker(die):
    """Sends one letter from the outbox, and ticks it off."""
    with psycopg.connect(url("s8")) as db:
        job = db.execute(NEXT).fetchone()
        if job is None:
            return
        if die == "before":
            os._exit(1)
        send(*job)
        if die == "after":
            os._exit(1)
        db.execute(
            "UPDATE outbox SET sent = now() WHERE id = %s",
            job[:1],
        )


if __name__ == "__main__":
    job, die = sys.argv[1:]
    if job == "careless":
        book_then_send(die)
    elif job == "book":
        book_with_outbox()
    else:
        worker(die)
