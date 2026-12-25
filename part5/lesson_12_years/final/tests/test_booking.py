"""The promises of the booking workflow. No model, no cost."""

import asyncio
import json

import pytest
from desk import talk
from staydesk.booking import booking
from staydesk.hotel_db import connect, create

WISH = {
    "room_type": "seaview-family",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
    "name": "Asha",
    "email": "asha@example.com",
}


def run(*answers, **changes):
    """Plays the workflow; returns questions and bookings."""
    wish = json.dumps({**WISH, **changes})
    log = asyncio.run(talk(booking, [wish, *answers]))
    with connect("try.db") as db:
        rows = db.execute("SELECT total FROM bookings").fetchall()
    return [text for who, text in log if who == "workflow"], rows


@pytest.fixture(autouse=True)
def fresh_hotel():
    create("try.db").close()


def test_nothing_is_booked_before_the_yes():
    questions, bookings = run()
    assert "Rs 19,600" in questions[0]  # price from the data
    assert bookings == []


def test_a_yes_books_at_the_price_we_showed():
    _, bookings = run("Yes!")
    assert [row["total"] for row in bookings] == [1_960_000]


@pytest.mark.parametrize(
    "answer",
    ["no", "yes, but the family room is too big", "maybe", ""],
)
def test_everything_else_is_not_a_yes(answer):
    assert run(answer)[1] == []


def test_a_full_hotel_asks_nothing():
    run("yes")  # the only family room
    questions, bookings = run(email="ben@example.com")
    assert questions == [] and len(bookings) == 1


def test_a_new_price_needs_a_new_yes():
    def slow_guest():
        yield json.dumps(WISH)
        with connect("try.db") as db:  # while the guest thinks
            db.execute(
                "UPDATE room_types SET price = price + 100"
            )
        yield "yes"

    asyncio.run(talk(booking, slow_guest()))
    with connect("try.db") as db:
        assert not db.execute("SELECT 1 FROM bookings").fetchall()
