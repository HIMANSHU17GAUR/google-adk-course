"""A guest needs a taxi. But this desk has no tool for a taxi."""

import asyncio

from google.adk import Agent

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, say

RULE = """
You can only do three things: tell facts about the hotel, set a wake-up call, and write a note for Nora.
For everything else, say honestly that you can't do it, and offer a note."""

honest = root_agent.clone(update={"instruction": root_agent.instruction + RULE})


async def order_taxi(room: int, to: str) -> str:
    """Orders a taxi. It comes to the front door."""
    return f"A taxi to the {to} for room {room} comes in 8 minutes."


with_tool = Agent(name="night_desk", model=LIVE_MODEL, instruction=root_agent.instruction, tools=[*root_agent.tools, order_taxi])


async def main():
    for title, agent in ("no tool", root_agent), ("no tool, but a rule", honest), ("with a tool", with_tool):
        print(f"--- {title}")
        phone = Phone(agent)
        await phone.call(say("taxi"))
        phone.save("taxi_" + title.replace(",", "").replace(" ", "_"))


if __name__ == "__main__":
    asyncio.run(main())
