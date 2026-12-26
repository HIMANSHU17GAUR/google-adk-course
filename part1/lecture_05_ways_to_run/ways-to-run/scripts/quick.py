"""The shortest way: one question, one line."""

import asyncio

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner

from agents.parcel_agent.agent import root_agent

load_dotenv()


async def main():
    runner = InMemoryRunner(agent=root_agent)
    await runner.run_debug("Where is parcel A100?")


asyncio.run(main())
