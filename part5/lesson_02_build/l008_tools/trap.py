"""Book, cancel, book again. The simple way to cancel is a trap."""
import os
from types import SimpleNamespace

from hotel_db import connect, create

os.environ["STAYDESK_DB"] = "trap.db"
from tools import book_room, check_rooms          # noqa: E402

STAY = ("seaview-double", "2027-01-08", "2027-01-10")
CHAT = SimpleNamespace(session=SimpleNamespace(id="a"))


def book():
    return book_room(*STAY, "Asha", "asha@example.com", CHAT)


def free():
    return check_rooms(*STAY)["free"]


if __name__ == "__main__":
    create("trap.db").close()
    print("book        ", book())
    print("free rooms  ", free())

    print("cancel, the simple way")
    db = connect("trap.db")
    db.execute("UPDATE bookings SET status = 'cancelled'")
    db.execute("UPDATE stock SET free = free + 1 WHERE room_type = ?"
               " AND night >= ? AND night < ?", STAY)
    print("free rooms  ", free())

    print("book again  ", book())
    print("free rooms  ", free())
    row = db.execute("SELECT id, status FROM bookings").fetchone()
    print("in the table", *row)
