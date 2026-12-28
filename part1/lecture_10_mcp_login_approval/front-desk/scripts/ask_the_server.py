"""Another program talks to our agent, over MCP."""

import asyncio

from google.adk.agents import Agent

from scripts.connect import server
from scripts.helper import ask, names


async def main():
    for seconds in (2, 60):                      # the normal value of ADK is 5
        hotel = server("scripts.agent_as_server", seconds)
        print(f"\nwe wait up to {seconds} seconds, tool: {[tool.name for tool in await hotel.get_tools()]}")
        travel = Agent(name="travel_planner", model="gemini-3.8-flash", tools=[hotel],
                       instruction="You plan trips. One short sentence.")
        for question in ("Has Hotel Blue Door a room with two beds? What does it cost?",
                         "Who sleeps in room 7 there?"):
            result = await ask(travel, question)
            print(f"{question}\n   calls: {names(result.calls)}\n   agent: {result.text.strip()}")
        await hotel.close()


asyncio.run(main())
