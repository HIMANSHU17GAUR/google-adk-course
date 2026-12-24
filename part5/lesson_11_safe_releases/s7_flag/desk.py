"""StayDesk with a new tool behind a switch."""

from flags import is_on
from google.adk import Agent
from google.adk.tools import FunctionTool
from google.adk.tools.base_toolset import BaseToolset
from robot import Robot


def check_rooms(room_type: str) -> dict:
    """The price of a room for one night."""
    return {"rs": 6500}


def late_departure(hotel: str) -> dict:
    """What it costs to leave at 15:00 and not at 11:00."""
    return {"rs": 1500}


class Switched(BaseToolset):
    """ADK asks us for these tools again, for every message."""

    async def get_tools(self, readonly_context=None):
        if is_on("late_departure", readonly_context.user_id):
            return [FunctionTool(late_departure)]
        return []


root_agent = Agent(
    name="front_desk",
    model=Robot(),
    instruction="You are StayDesk. Use only your tools.",
    tools=[check_rooms, Switched()],
)
