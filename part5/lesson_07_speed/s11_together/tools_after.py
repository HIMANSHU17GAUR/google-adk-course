"""The same two tools, repaired."""

import time

from psycopg_pool import AsyncConnectionPool
from slow_road import FAR_ADDRESS
from tools_before import look_up

INDEX = "CREATE INDEX IF NOT EXISTS by_guest ON bookings (guest)"
JOIN = """SELECT b.arrive, r.name
  FROM bookings b
  JOIN guests g ON g.id = b.guest
  JOIN room_types r ON r.id = b.room_type
  WHERE g.email = %s ORDER BY b.arrive"""
TEN_MINUTES = 600  # hotel rules may be ten minutes old

pool = AsyncConnectionPool(FAR_ADDRESS, min_size=5, open=False)
kept = {}  # question: (good until, section)


async def my_bookings(email: str) -> list:
    """The bookings of a guest: day and room."""
    async with pool.connection() as db:  # borrowed, no blocking
        rows = await db.execute(JOIN, [email])
        return [[str(day), room] async for day, room in rows]


async def cached_look_up(node_input: str) -> str:
    """The same section, but from our own memory if we can."""
    until, text = kept.get(node_input, (0, ""))
    if time.monotonic() > until:
        text = await look_up(node_input)
        kept[node_input] = (time.monotonic() + TEN_MINUTES, text)
    return text


async def answering(request: str) -> str:
    """The section of the hotel documents. Answer only with it."""
    return await cached_look_up(request)
