"""The clock of server 2 is 5 seconds late. What does a chat do?

python wrong_clock.py
No model. We write the lines by hand, one after the other.
"""

import asyncio
import time

from google.adk.events import Event
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from pg import fresh, url

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}
LINES = [  # who writes, how late is the clock of its server
    ("user", "Is a room free?", 0),
    ("front_desk", "Yes, a double room.", 5),
    ("user", "Please book it.", 0),
    ("front_desk", "Booked: SD-1001.", 5),
]


async def main():
    chats = DatabaseSessionService(url("s4clock", "+asyncpg"))
    await chats.create_session(**CHAT)
    print("written:")
    for author, text, late in LINES:
        chat = await chats.get_session(**CHAT)  # a fresh look
        part = types.Part(text=text)
        role = "user" if author == "user" else "model"
        words = types.Content(role=role, parts=[part])
        now = time.time() - late
        await chats.append_event(
            chat,
            Event(author=author, content=words, timestamp=now),
        )
        print(f"  {author:11} {text}")
        await asyncio.sleep(0.1)
    print("read again:")
    for event in (await chats.get_session(**CHAT)).events:
        print(
            f"  {event.author:11} {event.content.parts[0].text}"
        )
    await chats.close()


fresh("s4clock")
asyncio.run(main())
