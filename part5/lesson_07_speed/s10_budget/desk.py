"""A small desk with one tool. The robot does not wait at all,
so every second that we measure is made by our own code."""

import asyncio
import itertools
import os

from google.adk import Agent
from robot import Robot

# The new version of a colleague: every tenth guest is also
# checked in the club of old customers. It is far away.
ASK_CLUB = os.environ.get("ASK_CLUB") == "yes"
number = itertools.count(1)


async def check_rooms(room: str) -> dict:
    """Free rooms of one type."""
    if ASK_CLUB and next(number) % 10 == 0:
        await asyncio.sleep(0.5)
    return {"room": room, "free": 2}


call = [("check_rooms", {"room": "garden-double"})]
front_desk = Agent(
    name="front_desk",
    model=Robot(turns=[(0, 0, call), (0, 0, "Two are free.")]),
    tools=[check_rooms],
)
