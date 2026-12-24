"""Two chats of one guest write user: notes at the same time.

python shared_notes.py
No model. Two session services, as if there were two servers.
"""

import asyncio

from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService

from pg import fresh, url

ASHA = {"app_name": "staydesk", "user_id": "asha"}
ROUNDS = 50


async def one_server(chat_id):
    """50 times: read the counter, add 1, and write a new note."""
    chats = DatabaseSessionService(url("s4notes", "+asyncpg"))
    chat = await chats.create_session(**ASHA, session_id=chat_id)
    for number in range(ROUNDS):
        state = await chats.get_user_state(**ASHA)
        notes = {
            "user:counter": state.get("counter", 0) + 1,
            f"user:{chat_id}-note-{number}": "hello",
        }
        actions = EventActions(state_delta=notes)
        await chats.append_event(
            chat, Event(author="front_desk", actions=actions)
        )
    await chats.close()


async def main():
    chats = DatabaseSessionService(url("s4notes", "+asyncpg"))
    await chats.prepare_tables()  # one of them, before the race
    await asyncio.gather(
        one_server("phone"), one_server("laptop")
    )
    chats = DatabaseSessionService(url("s4notes", "+asyncpg"))
    state = await chats.get_user_state(**ASHA)
    await chats.close()
    counter = state.pop("counter")
    print(f"written: {2 * ROUNDS} notes, each with its own name")
    print(f"found:   {len(state)} notes")
    print(f"written: {2 * ROUNDS} times counter = counter + 1")
    print(f"found:   counter = {counter}")


fresh("s4notes")
asyncio.run(main())
