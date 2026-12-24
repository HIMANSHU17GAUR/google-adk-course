"""We check the question to the database with a tiny day."""

import sqlite3

import pytest
from day import make_day
from unit_cost import lines


def test_a_tiny_day():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE usage (chat, hotel, feature, cents)")
    db.execute("CREATE TABLE bookings (id, chat, hotel)")
    db.executemany(
        "INSERT INTO usage VALUES (?, 'garden', 'talk', ?)",
        [("a", 1.0), ("a", 1.0), ("b", 4.0)],
    )
    db.execute("INSERT INTO bookings VALUES ('SD', 'a', 'x')")
    ((_, chats, booked, chat, its_chat, all_chats),) = lines(db)
    assert (chats, booked) == (2, 1)
    assert (chat, its_chat, all_chats) == (3.0, 2.0, 6.0)


def test_no_chat_is_lost():
    db = make_day()
    everything = db.execute("SELECT sum(cents) FROM usage")
    total = sum(line[1] * line[3] for line in lines(db))
    assert total == pytest.approx(everything.fetchone()[0])
