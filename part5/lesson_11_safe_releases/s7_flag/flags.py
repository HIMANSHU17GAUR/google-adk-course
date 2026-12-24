"""The switches of StayDesk. They live in a table, not in code.

python flags.py late_departure 100     on, for all guests
python flags.py late_departure 0       off
"""

import hashlib
import os
import sqlite3
import sys

FILE = os.getenv("FLAGS_DB", "flags.db")


def table():
    db = sqlite3.connect(FILE, timeout=5)
    db.execute(
        "CREATE TABLE IF NOT EXISTS flags"
        " (name TEXT PRIMARY KEY, percent INTEGER NOT NULL)"
    )
    return db


def turn(name, percent):
    with table() as db:
        db.execute(
            "INSERT INTO flags VALUES (?, ?) ON CONFLICT (name)"
            " DO UPDATE SET percent = excluded.percent",
            (name, percent),
        )


def is_on(name, guest):
    """No such switch means: off. The same guest, same answer."""
    row = (
        table()
        .execute(
            "SELECT percent FROM flags WHERE name = ?", (name,)
        )
        .fetchone()
    )
    code = hashlib.sha256(f"{name} {guest}".encode()).hexdigest()
    return int(code, 16) % 100 < (row[0] if row else 0)


if __name__ == "__main__":
    turn(sys.argv[1], int(sys.argv[2]))
