"""A note that looks saved, and is not.

python not_saved.py
"""

import asyncio
import os

from google.adk.events import Event, EventActions
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}


async def saved(chats):
    """What a new look into the database finds."""
    return (await chats.get_session(**CHAT)).state


async def main():
    if os.path.exists("notes.db"):
        os.remove("notes.db")
    chats = SqliteSessionService("notes.db")
    chat = await chats.create_session(**CHAT)

    chat.state["room"] = "family"  # only our own copy
    print("1. I write into chat.state")
    print("   my copy:     ", chat.state)
    print("   the database:", await saved(chats))

    note = EventActions(state_delta={"room": "family"})
    await chats.append_event(
        chat, Event(author="front_desk", actions=note)
    )
    print("2. I add an event with a state_delta")
    print("   the database:", await saved(chats))


asyncio.run(main())
