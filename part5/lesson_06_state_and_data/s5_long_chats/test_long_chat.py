"""How much does the model get after 30 turns? No real model."""

import asyncio

import pytest

import long_chat
from ways import Meter, ways


@pytest.mark.parametrize(
    "number, name, messages",
    [
        (0, "send everything", 59),
        (1, "load 20 events", 21),
        (2, "filter: 10 turns", 19),
    ],
)
def test_messages_at_turn_30(number, name, messages, monkeypatch):
    monkeypatch.setattr(long_chat, "TURNS", 30)
    desk, writer = Meter(reply="yes"), Meter(reply="short")
    found, options, run_config = ways(writer)[number]
    asyncio.run(long_chat.talk(desk, options, run_config))
    assert found == name
    assert desk.sizes[-1][0] == messages


def test_a_summary_makes_the_request_smaller(monkeypatch):
    monkeypatch.setattr(long_chat, "TURNS", 30)
    desk, writer = Meter(reply="yes " * 50), Meter(reply="short")
    _, options, run_config = ways(writer)[3]
    asyncio.run(long_chat.talk(desk, options, run_config))
    assert len(writer.sizes) == 3  # after 10, 20 and 30 turns
    assert desk.sizes[-1][0] < 30
