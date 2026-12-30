"""The guest wants to know where the taxi is. The desk tells it again and again, until the guest says stop."""

import asyncio
from typing import AsyncGenerator

from google.adk import Agent

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, meanwhile, say


async def watch_taxi(room: int) -> AsyncGenerator[str, None]:
    """Follows the taxi of a room, and reports where it is. Call it only once."""
    for place in ("at the station, 6 minutes away", "at the harbour, 3 minutes away", "in our street", "at the front door"):
        yield f"The taxi for room {room} is {place}."
        await asyncio.sleep(7)


def stop_streaming(function_name: str):
    """Stops a tool that reports again and again.

    Args:
        function_name: The name of the tool to stop.
    """


desk = Agent(name="night_desk", model=LIVE_MODEL, tools=[*root_agent.tools, watch_taxi, stop_streaming],
             instruction=root_agent.instruction + "\n    Tell each new report of the taxi in one short sentence.")


async def main():
    for title, steps in ("until it is here", [say("where_taxi")]), ("until the guest says stop", [say("where_taxi"), meanwhile("enough", after=12)]):
        print(f"--- {title}")
        phone = Phone(desk)
        try:
            async with asyncio.timeout(38):
                await phone.call(*steps, wait_at_end=26)
        except TimeoutError:
            pass
        phone.save("taxi_coming_" + title.split()[-1])


if __name__ == "__main__":
    asyncio.run(main())
