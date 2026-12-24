"""The same question, and two tools: everything, or ten rows.

python short_result.py
"""

import json
import sqlite3

from prices import cents

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE bookings (id, hotel, room_type, guest, email,"
    " arrive, leave, total_rs, request)"
)


def all_bookings() -> dict:
    """All bookings."""
    rows = db.execute("SELECT * FROM bookings")
    return {"bookings": [dict(row) for row in rows]}


def arrivals(day: str) -> dict:
    """How many guests arrive on this day, and the first ten."""
    rows = db.execute(
        "SELECT guest, room_type, COUNT(*) OVER () AS found"
        " FROM bookings WHERE arrive = ? ORDER BY id LIMIT 10",
        (day,),
    ).fetchall()
    first = [[row["guest"], row["room_type"]] for row in rows]
    found = rows[0]["found"] if rows else 0
    return {"found": found, "first": first}


def fill(count=600):
    """Invented bookings, twenty arrivals a day."""
    for n in range(count):
        day = f"2027-01-{n % 30 + 1:02}"
        db.execute(
            "INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?,?)",
            [f"SD-{1000 + n}", "seaview", "seaview-double"]
            + [f"Guest {n}", f"guest{n}@example.com", day, day]
            + [6500, f"{n:016x}"],
        )


def main():
    fill()
    print("600 invented bookings. Who arrives on 8 January?")
    print("the tool gives back   characters  tokens*  US cents**")
    for name, result in (
        ("every booking", all_bookings()),
        ("a number, ten names", arrivals("2027-01-08")),
    ):
        size = len(json.dumps(result))
        tokens = size / 4
        price = cents("gemini-3.5-flash", tokens, 0)
        print(f"{name:<22}{size:>10,}{tokens:>9,.0f}", end="")
        print(f"{price:>11.2f}")
    print("*  about 4 characters for one token")
    print("** each time the model reads it, calculated")


if __name__ == "__main__":
    main()
