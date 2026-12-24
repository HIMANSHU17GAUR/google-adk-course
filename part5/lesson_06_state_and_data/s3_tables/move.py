"""StayDesk moves its chats from a SQLite file to PostgreSQL.

python move.py
ADK has no ready command for this, so we use its services.
"""

import asyncio
import os

from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types

from pg import fresh, url

APP = "staydesk"


async def fill(chats):
    """Three guests, four lines each, and one note per guest."""
    for guest in ("asha", "ravi", "meera"):
        names = {"app_name": APP, "user_id": guest}
        chat = await chats.create_session(
            **names, session_id=f"chat-{guest}"
        )
        for number in range(4):
            part = types.Part(text=f"line {number} of {guest}")
            note = {"user:lines": number + 1}
            await chats.append_event(
                chat,
                Event(
                    author="user",
                    content=types.Content(
                        role="user", parts=[part]
                    ),
                    actions=EventActions(state_delta=note),
                ),
            )


async def move(old, new):
    """Copies chat by chat, event by event, in the same order."""
    listed = await old.list_sessions(app_name=APP)
    for short in listed.sessions:  # the list has no events
        names = {"app_name": APP, "user_id": short.user_id}
        names["session_id"] = short.id
        full = await old.get_session(**names)
        copy = await new.create_session(**names, state=full.state)
        for event in full.events:
            await new.append_event(copy, event)
        check = await new.get_session(**names)
        same = (
            check.events == full.events
            and check.state == full.state
        )
        count = len(check.events)
        print(f"{short.id:12}{count} events  same: {same}")


async def main():
    if os.path.exists("chats.db"):
        os.remove("chats.db")
    old = SqliteSessionService("chats.db")
    await fill(old)
    new = DatabaseSessionService(url("s3move", "+asyncpg"))
    await move(old, new)
    await new.close()


fresh("s3move")
asyncio.run(main())
