"""A small hotel. One room is left, and two guests want it in the same second."""

import asyncio
import sqlite3
from pathlib import Path

from google.adk.agents import Agent

from scripts.helper import ask

FILE = Path("data/hotel.db")


def sql(command: str, *values) -> list:
    with sqlite3.connect(FILE, timeout=10) as db:
        return db.execute(command, values).fetchall()


async def book_wrong(guest: str) -> dict:
    """Books the last room for a guest."""
    free = sql("SELECT free FROM rooms")[0][0]              # 1. look
    await asyncio.sleep(0.3)                                #    the slow part in between
    if free < 1:
        return {"booked": False, "problem": "No room is free."}
    sql("UPDATE rooms SET free = ?", free - 1)              # 2. write
    sql("INSERT INTO bookings VALUES (?)", guest)
    return {"booked": True, "guest": guest}

async def book_right(guest: str) -> dict:
    """Books the last room for a guest."""
    await asyncio.sleep(0.3)
    taken = sql("UPDATE rooms SET free = free - 1 WHERE free > 0 RETURNING free")   # one step
    if not taken:
        return {"booked": False, "problem": "No room is free.", "help": "Offer another day."}
    sql("INSERT INTO bookings VALUES (?)", guest)
    return {"booked": True, "guest": guest}


async def evening(tool) -> None:
    FILE.parent.mkdir(exist_ok=True)
    FILE.unlink(missing_ok=True)
    sql("CREATE TABLE rooms (free INTEGER)")
    sql("CREATE TABLE bookings (guest TEXT)")
    sql("INSERT INTO rooms VALUES (1)")
    agent = Agent(name="hotel", model="gemini-3.5-flash-lite", tools=[tool],
                  instruction="You book rooms in a small hotel. Book at once. Max 15 words.")
    results = await asyncio.gather(ask(agent, "I am Olga. Please book the room for tonight."),
                                   ask(agent, "I am Tariq. Please book the room for tonight."))
    print(tool.__name__)
    for result in results:
        print("  ", result.text.strip()[:110])
    print("   rooms: 1   bookings:", [guest for guest, in sql("SELECT guest FROM bookings")])


for tool in (book_wrong, book_right):
    asyncio.run(evening(tool))
