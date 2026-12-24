"""One answer to the second task of "Try it yourself".

Asha must always get an answer, also when nothing is booked.
"""
import asyncio

import pytest
from desk import talk
from google.genai import types
from stand_in import WISH, StandIn
from staydesk.agent import root_agent
from staydesk.hotel_db import create


@pytest.fixture(autouse=True)
def fresh_hotel():
    create("try.db").close()


def play(wish, *lines):
    """The stand-in fills in the form, and then says one line."""
    model = StandIn(answers=[
        types.Part.from_function_call(name="booking", args=wish),
        types.Part(text="No problem.")])
    desk = root_agent.clone(update={"model": model})
    return asyncio.run(talk(desk, lines))


def test_maybe_still_gets_an_answer():
    # red, if the route "stop" of decide has a wrong letter
    log = play(WISH, "Please book it", "Maybe")
    assert log[-1][0] == "model"


def test_an_unknown_room_still_gets_an_answer():
    # red, if the route "stop" of quote has a wrong letter
    log = play({**WISH, "room_type": "penthouse"}, "Please book it")
    assert log[-1][0] == "model"
