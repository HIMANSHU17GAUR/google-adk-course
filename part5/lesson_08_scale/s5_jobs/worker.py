"""A worker: takes a job, writes the letter, takes the next.

python worker.py A
"""

import os
import sys
import time

from jobs import bury, connect, done, failed, take

name = sys.argv[1]
start = float(os.getenv("START", time.time()))


def say(text):
    clock = time.time() - start
    print(f"{clock:>4.1f} s  worker {name}  {text}", flush=True)


def write_letter(booking):
    """Slow work: one second for each letter."""
    time.sleep(1)
    if booking == "SD-9999":
        raise ValueError("no such booking")


db = connect()
while db.execute(
    "SELECT 1 FROM jobs WHERE done_at IS NULL"
).fetchone():
    for number, booking in bury(db):
        say(f"job {number} {booking}: 3 tries, to the dead jobs")
    job = take(db)
    if not job:
        time.sleep(0.1)
        continue
    number, booking, tries = job
    title = f"job {number} {booking}, try {tries}:"
    if number == 2 and tries == 1:
        say(f"{title} starts")  # the story kills us here
    try:
        write_letter(booking)
    except ValueError as error:
        failed(db, job, error)
        say(f"{title} error, {error}")
    else:
        new = done(db, job, name)
        say(f"{title} {'letter' if new else 'letter was there'}")
