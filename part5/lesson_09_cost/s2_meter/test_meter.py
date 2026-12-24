"""The promises of the meter. No real model, no cost."""

import asyncio

import desk
import pytest
import robot
from helper import two_agents
from meter import Meter
from streaming import SSE, Streamer

BOOK = "Please book a double room for me."


def play(says=BOOK, settings=None):
    """One chat with a new meter; returns what it wrote."""
    meter = Meter()
    guest = ("asha", "seaview", says)
    asyncio.run(desk.talk(meter, *guest, settings))
    return meter.db.execute("SELECT * FROM usage").fetchall()


def test_one_line_for_each_model_call():
    lines = play()
    assert [line[4] for line in lines] == [
        "check_rooms",
        "book_room",
        "book_room",
    ]
    assert {line[2:4] for line in lines} == {("asha", "seaview")}


def test_the_price_of_one_call():
    first = play()[0]
    assert first[6:10] == (360, 0, 42, 23)
    # 360 x 1.50 + 65 x 9.00 = 1,125 dollars for a million
    assert first[10] == pytest.approx(0.1125)


def test_a_stream_is_counted_once(monkeypatch):
    monkeypatch.setattr(desk.front_desk, "model", Streamer())
    assert len(play("Free?", SSE)) == 1


def test_an_unknown_model_has_no_price(monkeypatch):
    monkeypatch.setattr(robot, "FLASH", "gemini-9-flash")
    assert [line[10] for line in play()] == [None, None, None]


def test_two_meters_do_not_mix_their_guests():
    assert len(play()) == len(play()) == 3


def test_a_helper_agent_stays_with_the_chat(monkeypatch):
    monkeypatch.setattr(desk, "front_desk", two_agents())
    lines = play("Is my dog ok?")
    assert len(lines) == 3
    assert len({(line[1], line[11]) for line in lines}) == 1
