"""The partner hotel does not answer today. Four versions."""

import asyncio
import time

from limit import limit


def old_library(room):
    """Blocks for 5 seconds, and nobody can stop it."""
    time.sleep(5)
    return {"room": room, "free": 1}


async def no_limit(room: str) -> dict:
    """Free rooms in the partner hotel."""
    await asyncio.sleep(3600)  # it hangs: one hour


@limit(2)
async def with_limit(room: str) -> dict:
    """Free rooms in the partner hotel."""
    await asyncio.sleep(3600)


@limit(2)
async def limit_but_blocks(room: str) -> dict:
    """Free rooms in the partner hotel."""
    return old_library(room)


@limit(2)
async def limit_and_thread(room: str) -> dict:
    """Free rooms in the partner hotel."""
    return await asyncio.to_thread(old_library, room)
