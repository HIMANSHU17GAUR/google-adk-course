"""Is a room free? Two ways to count, and one is wrong."""
from hotel_db import create, nights

ROOM = "seaview-double"         # the hotel has two of these
BOOKED = [("Asha", "2027-01-08", "2027-01-10"),
          ("Ravi", "2027-01-10", "2027-01-12")]
WANTED = ("2027-01-08", "2027-01-12")


def by_bookings(db, arrive, leave):
    """Rooms minus every booking that touches these days."""
    touching = db.execute(
        "SELECT COUNT(*) FROM bookings WHERE room_type = ?"
        " AND arrive < ? AND leave > ?",
        (ROOM, leave, arrive))
    return 2 - touching.fetchone()[0]


def by_nights(db, arrive, leave):
    """The night with the fewest free rooms decides."""
    fewest = db.execute(
        "SELECT MIN(free) FROM stock WHERE room_type = ?"
        " AND night >= ? AND night < ?",
        (ROOM, arrive, leave))
    return fewest.fetchone()[0]


def add(db, n, name, arrive, leave):
    db.execute("INSERT INTO guests VALUES (?,?,?)",
               (n, name, f"{name.lower()}@example.com"))
    db.execute(
        "INSERT INTO bookings VALUES (?,?,?,?,?,?,?,'booked')",
        (f"SD-{n}", f"r{n}", n, ROOM, arrive, leave, 1_300_000))
    for night in nights(arrive, leave):
        db.execute(
            "UPDATE stock SET free = free - 1"
            " WHERE room_type = ? AND night = ?", (ROOM, night))
    print(f"{name:5} {arrive} to {leave}")


if __name__ == "__main__":
    db = create("demo.db")
    for n, booking in enumerate(BOOKED, 1):
        add(db, n, *booking)
    print(f"\nWanted: {WANTED[0]} to {WANTED[1]}")
    print("by bookings:", by_bookings(db, *WANTED), "free")
    print("by nights:  ", by_nights(db, *WANTED), "free")
