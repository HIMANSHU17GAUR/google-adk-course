"""The guest taps Book twice. How many rooms are gone?"""
import os
from types import SimpleNamespace

from hotel_db import create

os.environ["STAYDESK_DB"] = "twice.db"
from tools import book_room, check_rooms          # noqa: E402

STAY = ("seaview-double", "2027-01-08", "2027-01-10")
ASHA = ("Asha", "asha@example.com")


def chat(name):
    return SimpleNamespace(session=SimpleNamespace(id=name))


if __name__ == "__main__":
    create("twice.db").close()
    print("before      ", check_rooms(*STAY))
    print("first tap   ", book_room(*STAY, *ASHA, chat("a")))
    print("second tap  ", book_room(*STAY, *ASHA, chat("a")))
    print("after       ", check_rooms(*STAY))
    print("\nlong stay   ", book_room(
        STAY[0], "2027-01-08", "2027-02-08", *ASHA, chat("a")))
    print("wrong order ", book_room(
        STAY[0], "2027-01-10", "2027-01-08", *ASHA, chat("a")))
    print("wrong name  ", check_rooms("penthouse", *STAY[1:]))
