"""The arrivals of one day: many small queries, or one join."""

import asyncio

from db import ADDRESS, connect, middle_ms
from slow_road import slow_road

DAY = "2027-01-05"
JOIN = """SELECT b.id, g.name AS guest, r.name AS room
  FROM bookings b
  JOIN guests g ON g.id = b.guest
  JOIN room_types r ON r.id = b.room_type
  WHERE b.arrive = %s ORDER BY b.id"""


def many_queries(db, day):
    """Reads the list, and then asks again for every line."""
    count, lines = 1, []
    found = db.execute(
        "SELECT * FROM bookings WHERE arrive = %s ORDER BY id",
        [day],
    ).fetchall()
    for b in found:
        guest = db.execute(
            "SELECT name FROM guests WHERE id = %s", [b["guest"]]
        ).fetchone()
        room = db.execute(
            "SELECT name FROM room_types WHERE id = %s",
            [b["room_type"]],
        ).fetchone()
        count += 2
        lines.append((b["id"], guest["name"], room["name"]))
    return count, lines


def one_join(db, day):
    """The database puts the three tables together."""
    rows = db.execute(JOIN, [day]).fetchall()
    return 1, [(r["id"], r["guest"], r["room"]) for r in rows]


def measure(address):
    with connect(address) as db:
        trip = middle_ms(lambda: db.execute("SELECT 1"), times=21)
        print(f"  the smallest query takes {trip:.2f} ms")
        for way in (many_queries, one_join):
            count, lines = way(db, DAY)
            took = middle_ms(lambda: way(db, DAY))
            print(f"  {way.__name__:<14}", end="")
            print(f"{len(lines):>4} lines", end="")
            print(f"{count:>5} x asked{took:>8,.1f} ms")


async def main():
    print("on this laptop, no distance")
    measure(ADDRESS)
    async with slow_road() as far_address:
        print("with a pretend network in the middle")
        await asyncio.to_thread(measure, far_address)


if __name__ == "__main__":
    asyncio.run(main())
