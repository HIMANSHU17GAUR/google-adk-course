"""A page that always says: read the next page.

python loop.py
"""

import asyncio

from google.adk import Agent
from google.adk.agents.invocation_context import (
    LlmCallsLimitExceededError,
)
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from robot import Looper, bill

PLUG = 1_000  # here we pull the plug ourselves


def read_page() -> dict:
    """Reads one page of the price list."""
    return {"text": "The list goes on. Read the next page."}


async def run(settings):
    """One question. How many model calls, and how it ended."""
    model = Looper(stop_after=PLUG - 1)
    desk = Agent(name="desk", model=model, tools=[read_page])
    runner = InMemoryRunner(agent=desk)
    try:
        await runner.run_debug(
            "What is the price?", run_config=settings, quiet=True
        )
    except LlmCallsLimitExceededError:
        return model.calls, "ADK stopped it"
    return model.calls, "we pulled the plug"


async def main():
    print("One question, stand-in model, calculated prices")
    print("max_llm_calls   calls      tokens  dollars", end="")
    print("  with cache  the end")
    for name, settings in (
        ("0 = no limit", RunConfig(max_llm_calls=0)),
        ("default", RunConfig()),
        ("15", RunConfig(max_llm_calls=15)),
    ):
        calls, end = await run(settings)
        tokens, price = bill(calls)
        cached = bill(calls, cache=True)[1]
        print(f"{name:<14}{calls:>7,}{tokens:>12,}", end="")
        print(f"{price / 100:>9.2f}{cached / 100:>12.2f}", end="")
        print(f"  {end}")


if __name__ == "__main__":
    asyncio.run(main())
