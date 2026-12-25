"""Do we really delete? We ask the data, not the job.

A small database with made-up rows. One job stopped in August,
and nobody noticed it.     python oldest.py
"""

import sqlite3
from datetime import date

TODAY = date(2027, 1, 5)
PROMISE = {  # table: after how many days must a row be gone?
    "chats": 30,
    "tickets": 30,
    "guest_cards": 365,
}
ROWS = {  # the last day of some rows, made up
    "chats": ["2026-12-09", "2026-12-28", "2027-01-05"],
    "tickets": ["2026-08-11", "2026-11-02", "2027-01-04"],
    "guest_cards": ["2026-02-14", "2027-01-03"],
}


def small_hotel():
    db = sqlite3.connect(":memory:")
    for table, days in ROWS.items():
        db.execute(f"CREATE TABLE {table} (last_used)")
        rows = [(day,) for day in days]
        db.executemany(f"INSERT INTO {table} VALUES (?)", rows)
    return db


def oldest(db, table):
    """How many days old is the oldest row?"""
    query = f"SELECT min(last_used) FROM {table}"
    [day] = db.execute(query).fetchone()
    return (TODAY - date.fromisoformat(day)).days if day else 0


if __name__ == "__main__":
    db = small_hotel()
    print("made-up rows, 5 January 2027")
    print(f"{'table':<13}{'promise':>8}{'oldest':>8}  days")
    for table, limit in PROMISE.items():
        days = oldest(db, table)
        note = "ok" if days <= limit else "TOO OLD"
        print(f"{table:<13}{limit:>8}{days:>8}  {note}")
