"""The promises of our booking tools, as tests: python -m pytest -q"""
from types import SimpleNamespace

import pytest
from hotel_db import connect, create
from tools import book_room, check_rooms

FRI, SAT, SUN, MON = (f"2027-01-{d:02}" for d in (8, 9, 10, 11))


@pytest.fixture(autouse=True)
def hotel(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    create(path).close()
    monkeypatch.setenv("STAYDESK_DB", path)
    return path


def book(room, arrive, leave, who="asha", chat="a"):
    session = SimpleNamespace(session=SimpleNamespace(id=chat))
    return book_room(room, arrive, leave, who,
                     f"{who}@example.com", session)


def test_last_room_is_sold_once():
    assert book("seaview-family", FRI, SUN)["booked"]
    assert not book("seaview-family", FRI, SUN, "ravi")["booked"]


def test_a_full_night_leaves_the_others_untouched():
    book("seaview-family", SAT, SUN)
    assert not book("seaview-family", FRI, MON, "ravi")["booked"]
    assert check_rooms("seaview-family", FRI, SAT)["free"] == 1


def test_leaving_day_can_be_sold():
    assert book("seaview-family", FRI, SUN)["booked"]
    assert book("seaview-family", SUN, MON, "ravi")["booked"]


def test_same_request_gives_same_booking():
    first = book("seaview-double", FRI, SUN)
    again = book("seaview-double", FRI, SUN)
    assert first["id"] == again["id"]
    assert check_rooms("seaview-double", FRI, SUN)["free"] == 1


def test_price_comes_from_the_database(hotel):
    answer = book("seaview-double", FRI, SUN)
    assert answer["total_rs"] == 13_000
    saved = connect(hotel).execute("SELECT total FROM bookings")
    assert saved.fetchone()[0] == 1_300_000
