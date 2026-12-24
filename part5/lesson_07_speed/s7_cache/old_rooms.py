"""The danger: we cache the free rooms for five minutes."""

import os
from types import SimpleNamespace

os.environ["STAYDESK_DB"] = "try.db"

from cache import TimedCache  # noqa: E402
from staydesk.hotel_db import create  # noqa: E402
from staydesk.tools import book_room, check_rooms  # noqa: E402

STAY = ("seaview-family", "2027-01-08", "2027-01-10")
now = [0]
cache = TimedCache(300, clock=lambda: now[0])


def cached_rooms():
    return cache.get(STAY, lambda: check_rooms(*STAY))["free"]


def book(name):
    chat = SimpleNamespace(session=SimpleNamespace(id=name))
    done = book_room(*STAY, name, f"{name}@example.com", chat)
    return done.get("id") or "no: " + done["reason"]


def look(clock, seconds):
    now[0] = seconds
    row = f"cache says {cached_rooms()} free"
    real = check_rooms(*STAY)["free"]
    print(f"{clock}  Asha asks:  {row}, really {real}")


def main():
    create("try.db").close()
    print("the only family room at Seaview, 8 to 10 January")
    look("18:00:00", 0)
    print("18:00:20  Ravi books: ", book("ravi"))
    look("18:00:40", 40)
    print("18:00:50  Asha books: ", book("asha"))
    look("18:05:01", 301)


if __name__ == "__main__":
    main()
