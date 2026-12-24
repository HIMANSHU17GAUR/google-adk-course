"""What must survive a killed server? No model, no cost."""

import os

import pytest

from buffered import one_life
from keep_chat import life


@pytest.fixture(autouse=True)
def no_old_files():
    for old in ("chats.db", "database.db"):
        if os.path.exists(old):
            os.remove(old)


@pytest.mark.parametrize(
    "place, left",
    [
        ("memory", "no chat"),
        ("sqlite file", "6"),
        ("database, sqlite", "6"),
    ],
)
def test_the_chat_after_a_kill(place, left):
    first, before = life(place, "talk")
    second, after = life(place, "read")
    assert first != second
    assert (before, after) == ("6", left)


@pytest.mark.parametrize(
    "way, left", [("buffered", 0), ("buffered + flush", 50)]
)
def test_only_a_flush_is_safe(way, left):
    assert one_life("database, postgres", way)[1] == left
