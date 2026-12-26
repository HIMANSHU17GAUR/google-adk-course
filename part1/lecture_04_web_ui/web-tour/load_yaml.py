"""Loads an agent from a YAML file, and asks it one question."""
import asyncio

from dotenv import load_dotenv
from google.adk.agents import config_agent_utils
from google.adk.runners import InMemoryRunner

load_dotenv()


async def main():
    agent = config_agent_utils.from_config("agents/faq_agent/root_agent.yaml")
    print("Loaded:", type(agent).__name__, agent.name)
    runner = InMemoryRunner(agent=agent)
    await runner.run_debug("How long does delivery take?", quiet=False)


asyncio.run(main())
