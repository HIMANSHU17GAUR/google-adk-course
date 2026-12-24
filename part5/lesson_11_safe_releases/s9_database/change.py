"""The column email becomes contact. Two servers never stop.

python change.py one     rename it, then release the new code
python change.py other   release the new code, then rename it
python change.py three   expand, move, contract
python change.py hurry   move the data before the code is ready
"""

import sys
import time

from hotel import connect, new_table
from servers import Hotel

EXPAND = """ALTER TABLE guests ADD COLUMN contact TEXT,
            ALTER COLUMN email DROP NOT NULL"""
MOVE = """UPDATE guests SET contact = email
          WHERE contact IS NULL AND id BETWEEN %s AND %s"""
INDEX = """CREATE UNIQUE INDEX CONCURRENTLY one_contact
           ON guests (contact)"""
RENAME = "ALTER TABLE guests RENAME email TO contact"
CONTRACT = "ALTER TABLE guests DROP COLUMN email"
FORGOTTEN = "SELECT COUNT(*) FROM guests WHERE contact IS NULL"


def move(db, size=1000):
    """Small pieces: no guest waits long for a locked row."""
    [last] = db.execute("SELECT MAX(id) FROM guests").fetchone()
    for first in range(1, last + 1, size):
        db.execute(MOVE, (first, first + size - 1))
    db.execute(INDEX)


def plan_for(name, db, hotel):
    """The steps: a text, and what we do."""
    rename = ("rename the column", lambda: db.execute(RENAME))
    expand = ("1 expand: add contact", lambda: db.execute(EXPAND))
    work = ("2 move 20,000 old guests", lambda: move(db))
    end = ("3 contract: drop email", lambda: db.execute(CONTRACT))
    code_2 = (
        "release code 2: writes both",
        lambda: hotel.release(2),
    )
    code_3 = (
        "release code 3: only contact",
        lambda: hotel.release(3),
    )
    return {
        "one": [rename, code_3],
        "other": [code_3, rename],
        "three": [expand, code_2, work, code_3, end],
        "hurry": [expand, work, code_2, code_3, end],
    }[name]


def main(name):
    new_table()
    hotel = Hotel()
    time.sleep(1)
    print(
        "the step                       seconds   guests  errors"
    )
    print(
        "{:<31}{:>7}{:>9}{:>8}".format(
            "before", "", *hotel.news()
        )
    )
    with connect() as db:
        for text, do in plan_for(name, db, hotel):
            if "code 3" in text and name in ("three", "hurry"):
                [left] = db.execute(FORGOTTEN).fetchone()
                print(f"  guests without a contact: {left}")
                if left:
                    print("  STOP. Code 3 would not find them.")
                    break
            start = time.perf_counter()
            do()
            took = time.perf_counter() - start
            guests, errors = hotel.news()
            print(f"{text:<31}{took:>7.2f}{guests:>9}{errors:>8}")
    time.sleep(0.5)
    print(
        "{:<31}{:>7}{:>9}{:>8}".format("after", "", *hotel.news())
    )
    hotel.close()


if __name__ == "__main__":
    main(sys.argv[1])
