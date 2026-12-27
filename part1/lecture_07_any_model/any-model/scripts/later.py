"""The monthly report can wait. So it runs in the deferred tier, for half the price."""

import asyncio
import time

from google.adk.agents import Agent, RunConfig
from google.adk.models import Gemini, ServiceTier

from scripts.exam import TICKETS
from scripts.helper import ask

reporter = Agent(
    name="reporter",
    model=Gemini(model="gemini-3.8-flash", use_interactions_api=True),
    instruction="Write a report for the boss in three short sentences.",
)
config = RunConfig(service_tier=ServiceTier.DEFERRED, max_llm_calls=2)


async def main():
    tickets = "\n".join(text for _, text in TICKETS)
    print(time.strftime("%H:%M:%S"), "sent, now it waits in the queue")
    result = await ask(reporter, tickets, config=config)
    print(time.strftime("%H:%M:%S"), f"finished after {result.seconds:.0f} seconds")
    print(result.text)


asyncio.run(main())
