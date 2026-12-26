"""A hard limit: this run may call the model four times, not more."""

import asyncio

from dotenv import load_dotenv
from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner

from agents.stuck_agent.agent import root_agent

load_dotenv()


async def main():
    runner = InMemoryRunner(agent=root_agent)
    try:
        await runner.run_debug(
            "Where is parcel A100?",
            run_config=RunConfig(max_llm_calls=4),
            verbose=True,
        )
    except LlmCallsLimitExceededError as error:
        print("STOPPED:", error)
        print("For the customer: Sorry, I can't find the answer. A person will help you.")


asyncio.run(main())
