"""What ADK writes for one question with a tool. No model cost."""

import asyncio

import psycopg

from desk import open_desk, say
from pg import fresh, url


def count(table):
    with psycopg.connect(url("s3test")) as db:
        ask = f"SELECT count(*) FROM {table}"
        return db.execute(ask).fetchone()[0]


def test_one_question_with_a_tool_is_four_events():
    async def play():
        runner = open_desk("s3test")
        await say(runner, "asha", "chat-1", "Is a room free?")
        await runner.session_service.close()

    fresh("s3test")
    asyncio.run(play())
    assert count("sessions") == 1
    assert count("events") == 4
    assert count("app_states") == count("user_states") == 1
