"""Does the report name the right reason?"""

import sqlite3

import pytest
from day import TABLE, make_day
from report import TOP, why


def test_the_five_strange_chats_are_found():
    db = make_day()
    reasons = {row[0]: why(db, row) for row in db.execute(TOP)}
    assert reasons == {
        "chat-301": "a long chat: 24 messages",
        "chat-302": "a loop: 15 calls for one message",
        "chat-303": "much thinking: 7,400 tokens",
        "chat-304": "48,040 tokens more after all_bookings",
        "chat-305": "a long chat: 9 messages",
    }


def test_a_normal_chat_has_no_reason():
    db = sqlite3.connect(":memory:")
    db.execute(TABLE)
    line = ["a", 0, "talk", 400, 100, 50, 0.2]
    db.execute("INSERT INTO usage VALUES (?,?,?,?,?,?,?)", line)
    row = db.execute(TOP).fetchone()
    assert row[1] == pytest.approx(0.2)
    assert why(db, row) == "nothing special"
