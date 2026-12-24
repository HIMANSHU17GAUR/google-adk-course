"""How long does it take to save one line of a chat?

python how_fast.py
No model at all. 200 lines, 3 rounds, we show the middle one.
"""

import asyncio
import os
from statistics import median
from time import perf_counter

from google.adk.events import Event
from google.genai import types

from pg import fresh
from places import CHAT, PLACES

LINES = 200
TEXT = "A double room at Seaview is 6,500 rupees a night. " * 4


async def one_round(place):
    """Milliseconds for one line, and for reading the chat."""
    fresh("s1")
    for old in ("chats.db", "database.db"):
        if os.path.exists(old):
            os.remove(old)
    chats = PLACES[place]()
    chat = await chats.create_session(**CHAT)
    start = perf_counter()
    for _ in range(LINES):
        words = types.Content(
            role="model", parts=[types.Part(text=TEXT)]
        )
        await chats.append_event(
            chat, Event(author="front_desk", content=words)
        )
    saved = perf_counter()
    again = await chats.get_session(**CHAT)
    read = perf_counter()
    assert len(again.events) == LINES
    if hasattr(chats, "close"):
        await chats.close()
    return (saved - start) / LINES * 1000, (read - saved) * 1000


async def main():
    print(f"{LINES} lines of {len(TEXT)} characters each")
    print("where the chat lives  save 1 line  read all 200")
    for place in PLACES:
        rounds = [await one_round(place) for _ in range(3)]
        save, read = (median(x) for x in zip(*rounds))
        print(f"{place:21}{save:8.2f} ms{read:11.1f} ms")


asyncio.run(main())
