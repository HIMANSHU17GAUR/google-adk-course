"""The row is deleted. Are the letters gone from the disk?

python on_the_disk.py
We read the file of the table, as a thief of the disk would.
"""

from pathlib import Path

import psycopg

from pg import fresh, url

SECRET = b"asha@example.com"


def folder(db):
    """Where does our server keep its files?"""
    ask = "SHOW data_directory"
    return Path(db.execute(ask).fetchone()[0])


def on_the_disk(db):
    """Counts the secret in the file of the table."""
    db.execute("CHECKPOINT")  # write everything to the disk now
    ask = "SELECT pg_relation_filepath('letters')"
    file = folder(db) / db.execute(ask).fetchone()[0]
    return file.read_bytes().count(SECRET)


def in_the_diary(db):
    """The server also writes each change into its diary (WAL)."""
    files = (folder(db) / "pg_wal").glob("0*")
    return any(SECRET in file.read_bytes() for file in files)


def in_a_query(db):
    ask = "SELECT count(*) FROM letters WHERE line LIKE '%asha%'"
    return db.execute(ask).fetchone()[0]


fresh("s6disk")
steps = [
    (
        "INSERT",
        "INSERT INTO letters VALUES ('I am asha@example.com')",
    ),
    ("DELETE", "DELETE FROM letters WHERE line LIKE '%asha%'"),
    ("VACUUM", "VACUUM letters"),
    ("VACUUM FULL", "VACUUM FULL letters"),
]
with psycopg.connect(url("s6disk"), autocommit=True) as db:
    db.execute("CREATE TABLE letters (line TEXT)")
    db.execute("INSERT INTO letters VALUES ('a line that stays')")
    print("after         rows in a query   secrets in the file")
    for name, command in steps:
        db.execute(command)
        print(f"{name:14}{in_a_query(db):15}{on_the_disk(db):22}")
    print(
        "Is it still in the diary of the server?",
        in_the_diary(db),
    )
