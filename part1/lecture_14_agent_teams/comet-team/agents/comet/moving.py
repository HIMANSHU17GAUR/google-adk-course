"""A customer moves to a new home. One agent asks the questions, two others look something up."""

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from .team import SMALL


# These helpers bring back a result. They never give the customer to somebody else.
STAY = {"disallow_transfer_to_parent": True, "disallow_transfer_to_peers": True}


class Move(BaseModel):
    """This is what comes back."""
    new_address: str = Field(description="street, number, and city")
    day: str = Field(description="the day and the month, in the words of the customer", pattern=r"\d")   # without a number, it is not a day
    floor: str


def speed_at(address: str) -> dict:
    """Which speed is possible at this address?"""
    return {"address": address, "highest_plan": "Home 1000"}


def free_days(city: str) -> dict:
    """On which days does a technician have time in this city?"""
    return {"city": city, "days": ["3 March", "5 March", "9 March"]}


mover = Agent(
    name="mover", model=SMALL, mode="task", output_schema=Move, **STAY,
    description="Collects everything that we need for moving a line: new address, floor, and day.",
    instruction="Collect the new address with street, number and city, the floor, and the day. Ask for one thing at a time. "
                "Only write down what the customer has said. Something is missing? Ask. When you have everything, finish the task.")

speed = Agent(
    name="speed", model=SMALL, mode="single_turn", tools=[speed_at], **STAY,
    description="Finds out which plan is possible at an address.",
    instruction="Look up the address. Answer with one short sentence.")

calendar = Agent(
    name="calendar", model=SMALL, mode="single_turn", tools=[free_days], **STAY,
    description="Knows the free days of the technicians in a city.",
    instruction="Look up the city. Answer with one short sentence.")

MOVING = """A customer wants to move? First, the mover collects the data. Then ask speed and calendar, both at the same time.
Then move the line, and tell the customer the result in two sentences. The plan stays the same."""
