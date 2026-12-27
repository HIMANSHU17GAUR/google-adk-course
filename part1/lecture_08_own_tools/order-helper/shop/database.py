"""The small database of our shop. It is one file: data/shop.db"""

import sqlite3
from datetime import date, timedelta
from pathlib import Path

FILE = Path(__file__).parent.parent / "data" / "shop.db"

TABLES = """
CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT, email TEXT, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer TEXT, item TEXT, size TEXT,
    cents INTEGER, status TEXT, ordered TEXT, delivered TEXT, address TEXT);
CREATE TABLE stock (item TEXT, size TEXT, pieces INTEGER, PRIMARY KEY (item, size));
CREATE TABLE returns (order_id TEXT PRIMARY KEY, reason TEXT, created TEXT);
"""


def days_ago(number: int) -> str:
    return (date.today() - timedelta(days=number)).isoformat()


def connect(read_only: bool = False) -> sqlite3.Connection:
    mode = "ro" if read_only else "rwc"
    db = sqlite3.connect(f"file:{FILE}?mode={mode}", uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    return db


def fill() -> None:
    """Creates the database again, always with the same shop."""
    FILE.parent.mkdir(exist_ok=True)
    FILE.unlink(missing_ok=True)
    db = connect()
    db.executescript(TABLES)
    db.executemany("INSERT INTO customers VALUES (?,?,?,?)", [
        ("C1", "Ana Costa", "ana@example.com", "+351 555 0101"),
        ("C2", "Ben Okafor", "ben@example.com", "+44 555 0102"),
        ("C3", "Mira Shah", "mira@example.com", "+91 555 0103"),
    ])
    db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)", [
        ("A-1042", "C1", "rain jacket", "M", 12900, "delivered", days_ago(15), days_ago(12),
         "Rua Verde 8, Porto"),
        ("A-1043", "C2", "camping lamp", "-", 3490, "on the way", days_ago(3), None,
         "12 Mill Lane, Leeds"),
        ("A-1044", "C3", "hiking boots", "42", 17990, "packed", days_ago(1), None,
         "5 Lake Road, Pune"),
        ("A-1045", "C1", "backpack", "-", 8900, "delivered", days_ago(50), days_ago(45),
         "Rua Verde 8, Porto"),
    ])
    db.executemany("INSERT INTO stock VALUES (?,?,?)", [
        ("rain jacket", "S", 4), ("rain jacket", "M", 0), ("rain jacket", "L", 7),
        ("hiking boots", "42", 3), ("hiking boots", "43", 1), ("camping lamp", "-", 25),
        ("backpack", "-", 6),
    ])
    db.commit()
    db.close()


if __name__ == "__main__":
    fill()
    with connect(read_only=True) as shop:
        for row in shop.execute("SELECT id, customer, item, status, delivered FROM orders"):
            print(*row, sep="  ")
