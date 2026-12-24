"""One slow partner, asked in three ways. It needs 3 seconds."""

import asyncio
import time

SECONDS = 3


def old_library(room):
    """Many older libraries look like this: they block."""
    time.sleep(SECONDS)
    return {"room": room, "free": 1}


async def blocks(room: str) -> dict:
    """Asks the partner hotel. All other guests must wait."""
    return old_library(room)


async def waits(room: str) -> dict:
    """Asks the partner hotel. Others may work meanwhile."""
    await asyncio.sleep(SECONDS)  # a library with async calls
    return {"room": room, "free": 1}


async def in_a_thread(room: str) -> dict:
    """Asks the partner hotel with the old library, but aside."""
    return await asyncio.to_thread(old_library, room)
