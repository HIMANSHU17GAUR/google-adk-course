"""The rules of the four kinds of state. No model, no cost."""

import asyncio

import pytest
from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)

NOTES = {
    "room": 1,
    "user:language": 1,
    "app:pool": 1,
    "temp:x": 1,
}


@pytest.fixture(params=["memory", "file"])
def chats(request, tmp_path):
    if request.param == "memory":
        return InMemorySessionService()
    return SqliteSessionService(str(tmp_path / "chats.db"))


async def write_and_look(chats, user, chat_id):
    first = await chats.create_session(
        app_name="staydesk", user_id="asha", session_id="chat-1"
    )
    note = EventActions(state_delta=dict(NOTES))
    await chats.append_event(
        first, Event(author="x", actions=note)
    )
    names = {"app_name": "staydesk", "user_id": user}
    names["session_id"] = chat_id
    chat = await chats.get_session(**names)
    chat = chat or await chats.create_session(**names)
    return set(chat.state)


@pytest.mark.parametrize(
    "user, chat_id, sees",
    [
        ("asha", "chat-1", {"room", "user:language", "app:pool"}),
        ("asha", "chat-2", {"user:language", "app:pool"}),
        ("ravi", "chat-3", {"app:pool"}),
    ],
)
def test_who_sees(chats, user, chat_id, sees):
    assert (
        asyncio.run(write_and_look(chats, user, chat_id)) == sees
    )
