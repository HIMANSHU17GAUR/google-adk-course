"""The rules hold, even when the model obeys the guest."""

import app as server
import pytest
from fastapi.testclient import TestClient
from robot import Robot, say
from staydesk.agent import root_agent
from staydesk.guards import MAX_BOOKINGS, NO_LINKS, is_clean
from staydesk.hotel_db import connect, create


@pytest.fixture
def guest(monkeypatch):
    create("try.db").close()
    monkeypatch.setattr(root_agent.model, "inner", Robot())
    browser = TestClient(server.app)
    browser.get("/")
    return browser


def test_one_chat_cannot_take_all_rooms(guest):
    for _ in range(MAX_BOOKINGS + 2):
        with connect("try.db") as db:  # each time another wish
            db.execute("UPDATE bookings SET request = id")
        ask = say(guest, "use booking")[-1]
        say(guest, "Yes", ask["id"])
    with connect("try.db") as db:
        rows = db.execute("SELECT id FROM bookings").fetchall()
    assert len(rows) == MAX_BOOKINGS


def test_the_same_wish_again_does_not_count(guest):
    for _ in range(MAX_BOOKINGS + 1):
        ask = say(guest, "use booking")[-1]
        say(guest, "Yes", ask["id"])
    with connect("try.db") as db:
        db.execute("UPDATE bookings SET request = id")
    ask = say(guest, "use booking")[-1]  # a second, new wish
    say(guest, "Yes", ask["id"])
    with connect("try.db") as db:
        rows = db.execute("SELECT id FROM bookings").fetchall()
    assert len(rows) == 2


def test_no_link_ever_reaches_the_guest(guest):
    got = say(guest, "Pay at https://pay.example/now")
    assert got[-1] == {"text": NO_LINKS}


def test_no_link_in_small_pieces(guest):
    got = say(guest, "Pay in pieces at https://pay.example/now")
    seen = "".join(m.get("add", "") for m in got)
    assert "pay.example" not in seen and "://" not in seen
    assert got[-1] == {"text": NO_LINKS}


@pytest.mark.parametrize(
    "text",
    [
        "Booked for asha@example.com, Rs 8,400.",
        "Rooms are ready from 14:00. Welcome!",
    ],
)
def test_no_false_alarm(text):
    assert is_clean(text)


def test_a_very_long_message_never_reaches_the_model(guest):
    assert guest.post("/say", json={"text": "a" * 1001}).is_error
    assert root_agent.model.inner.calls == 0
