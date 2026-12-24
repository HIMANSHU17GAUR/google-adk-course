"""Creates the StayDesk database, and opens it."""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
FIRST_NIGHT = date(2027, 1, 4)       # a Monday
DAYS = 28

HOTELS = [
    ("seaview", "Seaview", "Goa", "Asia/Kolkata"),
    ("garden", "Garden", "Jaipur", "Asia/Kolkata"),
]
ROOM_TYPES = [   # id, hotel, name, sleeps, price, rooms
    ("seaview-double", "seaview", "Double", 2, 650_000, 2),
    ("seaview-family", "seaview", "Family", 4, 980_000, 1),
    ("garden-double", "garden", "Double", 2, 420_000, 6),
]


def nights(arrive, leave):
    """The nights of a stay. The day you leave is not one."""
    day = date.fromisoformat(arrive)
    end = date.fromisoformat(leave)
    while day < end:
        yield day.isoformat()
        day += timedelta(days=1)


def connect(path):
    db = sqlite3.connect(path, timeout=30,
                         isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA journal_mode = WAL")
    return db


def create(path):
    for old in (path, f"{path}-wal", f"{path}-shm"):
        Path(old).unlink(missing_ok=True)
    db = connect(path)
    db.executescript((HERE / "schema.sql").read_text())
    fill(db)
    return db


def fill(db):
    db.executemany("INSERT INTO hotels VALUES (?,?,?,?)",
                   HOTELS)
    last = (FIRST_NIGHT + timedelta(days=DAYS)).isoformat()
    for *room, rooms in ROOM_TYPES:
        db.execute("INSERT INTO room_types VALUES (?,?,?,?,?)",
                   room)
        for night in nights(FIRST_NIGHT.isoformat(), last):
            db.execute("INSERT INTO stock VALUES (?,?,?)",
                       (room[0], night, rooms))
