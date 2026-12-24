"""Saving in the background is fast. What does the plug take?

python buffered.py
No model at all. 50 lines, then we kill the server. 3 times.
"""

import asyncio
import os
import signal
import subprocess
import sys
from statistics import median
from time import perf_counter

from google.adk.events import Event
from google.adk.sessions import BufferedSessionService

from pg import fresh
from places import CHAT, PLACES

LINES = 50
WAYS = ("direct", "buffered", "buffered + flush")


async def server(place, way):
    """Writes 50 lines, says how long it took, and is killed."""
    chats = PLACES[place]()
    if way != "direct":
        chats = BufferedSessionService(chats)
    chat = await chats.create_session(**CHAT)
    start = perf_counter()
    for number in range(LINES):
        line = Event(author="user", invocation_id=str(number))
        await chats.append_event(chat, line)
    if way == "buffered + flush":
        await chats.flush()  # wait until all is really saved
    print(f"{(perf_counter() - start) * 1000}", flush=True)
    os.kill(os.getpid(), signal.SIGKILL)


async def count(place):
    """A new look: how many lines are really there?"""
    chats = PLACES[place]()
    chat = await chats.get_session(**CHAT)
    await chats.close()
    return len(chat.events)


def one_life(place, way):
    """An empty place, a server that is killed, what is left."""
    fresh("s1")
    if os.path.exists("chats.db"):
        os.remove("chats.db")
    life = subprocess.run(
        [sys.executable, "buffered.py", place, way],
        capture_output=True,
        text=True,
    )
    return float(life.stdout), asyncio.run(count(place))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        asyncio.run(server(*sys.argv[1:]))
    print(
        f"{'where and way':37}our wait  written  after the kill"
    )
    for place in ("sqlite file", "database, postgres"):
        for way in WAYS:
            lives = [one_life(place, way) for _ in range(3)]
            waits, left = zip(*lives)
            left = ", ".join(str(n) for n in left)
            print(
                f"{place:20}{way:16}{median(waits):6.0f} ms"
                f"{LINES:>9}  {left}"
            )
