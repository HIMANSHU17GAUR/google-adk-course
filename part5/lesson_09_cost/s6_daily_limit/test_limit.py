"""The promises of the daily limit. No real model, no cost."""

import asyncio
from datetime import date

import pytest
from desk import ask, open_desk
from limit import SORRY, DailyLimit


def play(limit, guest, messages):
    runner = open_desk(limit)

    async def chat():
        return [await ask(runner, guest) for _ in range(messages)]

    said = asyncio.run(chat())
    return len(said) - said.count(SORRY)


def test_the_limit_is_never_broken():
    limit = DailyLimit(limit=5.0)
    assert play(limit, "robot", 20) == 10
    ((spent,),) = limit.db.execute("SELECT cents FROM spent")
    assert spent == pytest.approx(10 * 0.4371)


def test_guests_do_not_share_a_limit():
    limit = DailyLimit(limit=5.0)
    play(limit, "robot", 20)
    assert play(limit, "asha", 1) == 1


def test_tomorrow_is_a_new_day():
    limit = DailyLimit(limit=5.0)
    limit.today = lambda: date(2027, 1, 5)
    assert play(limit, "robot", 20) == 10
    limit.today = lambda: date(2027, 1, 6)
    assert play(limit, "robot", 1) == 1


def test_two_copies_with_one_file_share_the_limit(tmp_path):
    file = tmp_path / "spent.db"
    assert play(DailyLimit(file=file), "robot", 8) == 8
    assert play(DailyLimit(file=file), "robot", 8) == 2
