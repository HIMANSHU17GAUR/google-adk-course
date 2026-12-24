"""One chat, two writers. PostgreSQL must run. No model."""

import asyncio

import pytest
from google.adk.errors import StaleSessionError
from google.adk.events import Event
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)

from pg import fresh, url

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}


@pytest.fixture(params=["sqlite", "postgres"])
def two_servers(request, tmp_path):
    if request.param == "sqlite":
        file = str(tmp_path / "chats.db")
        return SqliteSessionService(file), SqliteSessionService(
            file
        )
    fresh("s4test")
    place = url("s4test", "+asyncpg")
    return DatabaseSessionService(place), DatabaseSessionService(
        place
    )


def test_the_second_writer_must_read_again(two_servers):
    async def play():
        one, two = two_servers
        await one.create_session(**CHAT)
        old = await two.get_session(**CHAT)
        await one.append_event(
            await one.get_session(**CHAT), Event(author="user")
        )
        with pytest.raises(StaleSessionError):
            await two.append_event(old, Event(author="user"))
        again = await two.get_session(**CHAT)
        await two.append_event(again, Event(author="user"))
        return len((await one.get_session(**CHAT)).events)

    assert asyncio.run(play()) == 2
