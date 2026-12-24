"""A worker dies, a job comes twice, and one job is broken."""

import os
import subprocess
import sys
import time

from jobs import connect, fresh, put

db = connect()
fresh(db)
for booking in ("SD-1001", "SD-1002", "SD-1003", "SD-1002"):
    put(db, booking)
put(db, "SD-9999")  # nobody knows this booking

env = {**os.environ, "START": str(time.time())}


def worker(name):
    return subprocess.Popen(
        [sys.executable, "worker.py", name],
        env=env,
        stdout=subprocess.PIPE,
        text=True,
    )


a = worker("A")
for line in a.stdout:
    print(line, end="")
    if "starts" in line:
        time.sleep(0.5)  # in the middle of the letter
        a.kill()
        print("       ---- worker A is killed ----", flush=True)
b = worker("B")
for line in b.stdout:
    print(line, end="", flush=True)

letters = db.execute(
    "SELECT booking, worker FROM letters ORDER BY booking"
).fetchall()
print("letters:  ", ", ".join(f"{b} by {w}" for b, w in letters))
dead = db.execute("SELECT * FROM dead_jobs").fetchall()
print("dead jobs:", dead)
