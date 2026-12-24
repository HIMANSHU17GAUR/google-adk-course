"""The desk of the speed test, and a friendly new agent."""

import os

from google.adk import Agent, Workflow
from robot import Robot


def check_rooms(room: str) -> dict:
    """Free rooms of one type."""
    return {"room": room, "free": 2}


call = [("check_rooms", {"room": "garden-double"})]
desk = front_desk = Agent(
    name="front_desk",
    model=Robot(turns=[(0, 0, call), (0, 0, "Two are free.")]),
    tools=[check_rooms],
)
# The change of a colleague: a second agent makes it friendlier.
if os.environ.get("FRIENDLY") == "yes":
    friendly = Agent(
        name="friendly",
        model=Robot(turns=[(0, 0, "Good news! Two are free.")] * 9),
    )
    desk = Workflow(
        name="desk", edges=[("START", front_desk, friendly)]
    )
