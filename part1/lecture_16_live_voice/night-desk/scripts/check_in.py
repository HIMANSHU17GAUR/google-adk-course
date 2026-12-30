"""A check-in in two steps, as a graph. Each step has its own agent, and all of them speak in the same call."""

import asyncio

from google.adk import Agent
from google.adk.workflow import START, Workflow
from pydantic import BaseModel

from agents.night_desk.agent import LIVE_MODEL
from scripts.phone import Phone, say


class Guest(BaseModel):
    name: str
    nights: int


def key_box(node_input: Guest) -> str:
    """No model here. The code decides who gets a key."""
    print(f"        the code checks the booking of {node_input.name}")
    return f"{node_input.name} has room 9, for {node_input.nights} nights. The code of the key box is 4711."


who = Agent(
    name="who_is_it", model=LIVE_MODEL, mode="task", output_schema=Guest,
    instruction="You are the night desk of the Hotel Seagull. Ask for the name and for the number of nights, one question at a time. Then finish your task.")

key = Agent(
    name="gives_the_key", model=LIVE_MODEL, mode="task",
    instruction="A guest is at the door. Tell the guest the room and the code of the key box, slowly, digit by digit. Then say good night and finish your task.")

check_in = Workflow(name="check_in", edges=[(START, who, key_box, key)])


async def main():
    phone = Phone(check_in)
    try:
        async with asyncio.timeout(50):
            await phone.call(say("at_the_door"), say("three_nights"))
    except TimeoutError:
        print("        50 seconds are over")
    phone.save("check_in")


if __name__ == "__main__":
    asyncio.run(main())
