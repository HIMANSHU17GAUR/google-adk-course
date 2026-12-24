"""Four stories: one booking, one letter, and some crashes.

python crash.py
No model.
"""

import subprocess
import sys

import psycopg

from outbox import MAIL, TABLES
from pg import fresh


def process(job, die=""):
    """Each job is a process of its own, so it can really die."""
    subprocess.run([sys.executable, "outbox.py", job, die])


def story(*jobs):
    """New tables, an empty mailbox, and then the processes."""
    with psycopg.connect(fresh("s8")) as db:
        db.execute(TABLES)
    MAIL.write_text("")
    for job in jobs:
        process(*job)
    letters = MAIL.read_text().splitlines()
    MAIL.unlink()
    numbers = {line.split()[0] for line in letters}
    return len(letters), len(numbers)


WORKER = ("worker",)
STORIES = {
    "no outbox, dies after the booking": [("careless", "yes")],
    "outbox, nobody dies": [("book",), WORKER],
    "outbox, worker dies before sending": [
        ("book",),
        ("worker", "before"),
        WORKER,
    ],
    "outbox, worker dies after sending": [
        ("book",),
        ("worker", "after"),
        WORKER,
    ],
}

if __name__ == "__main__":
    title = "one booking, one letter"
    print(f"{title:36}arrived  kept (each number once)")
    for title, jobs in STORIES.items():
        letters, numbers = story(*jobs)
        print(f"{title:36}{letters:7}{numbers:6}")
