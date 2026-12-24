import asyncio

import pytest
from desk import talk
from google.genai import types
from stand_in import WISH, StandIn
from staydesk.agent import root_agent
from staydesk.hotel_db import connect, create


@pytest.fixture(autouse=True)
def fresh_hotel():
    create("try.db").close()


def test_a_yes_books_through_the_whole_team():
    model = StandIn(answers=[
        types.Part.from_function_call(name="booking", args=WISH),
        types.Part(text="Your room is booked.")])
    desk = root_agent.clone(update={"model": model})

    log = asyncio.run(talk(desk, ["Please book it", "Yes"]))

    assert [who for who, _ in log] == [
        "guest", "calls", "workflow", "guest", "model"]
    with connect("try.db") as db:
        rows = db.execute("SELECT id FROM bookings").fetchall()
    assert len(rows) == 1


def test_the_agent_has_no_back_door():
    tools = asyncio.run(root_agent.canonical_tools())
    names = [tool.name for tool in tools]
    assert names == ["check_rooms", "booking"]
