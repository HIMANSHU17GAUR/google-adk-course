"""The same two slow tools, written in three ways.

Each one waits for one second, like a slow partner far away.
"""

import asyncio
import time

WAIT = 1


async def rooms_async(night: str) -> dict:
    """Free rooms. It waits politely: others may work."""
    await asyncio.sleep(WAIT)
    return {"free": 2}


async def pets_async(hotel: str) -> dict:
    """The rule about pets. It waits politely, too."""
    await asyncio.sleep(WAIT)
    return {"pets": "up to 10 kg, Rs 800"}


def rooms_sync(night: str) -> dict:
    """Free rooms. A normal function: it blocks the program."""
    time.sleep(WAIT)
    return {"free": 2}


def pets_sync(hotel: str) -> dict:
    """The rule about pets. It blocks, too."""
    time.sleep(WAIT)
    return {"pets": "up to 10 kg, Rs 800"}


async def rooms_wrong(night: str) -> dict:
    """It says async, but it blocks like a normal function."""
    time.sleep(WAIT)
    return {"free": 2}


async def pets_wrong(hotel: str) -> dict:
    """The same mistake."""
    time.sleep(WAIT)
    return {"pets": "up to 10 kg, Rs 800"}
