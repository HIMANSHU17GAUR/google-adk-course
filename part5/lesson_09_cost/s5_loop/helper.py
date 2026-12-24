"""Does the limit also count the calls of a helper?

python helper.py
"""

import asyncio

from google.adk import Agent, Workflow
from google.adk.agents.invocation_context import (
    LlmCallsLimitExceededError,
)
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from google.adk.tools.agent_tool import AgentTool
from pydantic import BaseModel
from robot import Looper

LIMIT = 15


class Question(BaseModel):
    text: str = "What is the price?"


def read_page() -> dict:
    """Reads one page of the price list."""
    return {"text": "The list goes on."}


async def run(as_workflow):
    """Desk and helper: each one stops alone after 15 calls."""
    desk_model = Looper(tool="helper", stop_after=LIMIT - 1)
    helper_model = Looper(tool="read_page", stop_after=LIMIT - 1)
    helper = Agent(
        name="reader" if as_workflow else "helper",
        description="Finds a price.",
        model=helper_model,
        tools=[read_page],
    )
    tool = AgentTool(helper)
    if as_workflow:
        tool = Workflow(
            name="helper",
            description="Finds a price.",
            input_schema=Question,
            edges=[("START", helper)],
        )
    desk = Agent(name="desk", model=desk_model, tools=[tool])
    end = "nobody stopped it"
    try:
        await InMemoryRunner(agent=desk).run_debug(
            "What is the price?",
            run_config=RunConfig(max_llm_calls=LIMIT),
            quiet=True,
        )
    except LlmCallsLimitExceededError:
        end = "ADK stopped it"
    return desk_model.calls, helper_model.calls, end


async def main():
    print(f"One question, max_llm_calls={LIMIT}, stand-in model")
    print("the helper is    desk  helper  together  the end")
    for name, as_workflow in (
        ("an AgentTool", False),
        ("in a Workflow", True),
    ):
        desk, helper, end = await run(as_workflow)
        print(f"{name:<15}{desk:>6}{helper:>8}", end="")
        print(f"{desk + helper:>10}  {end}")


if __name__ == "__main__":
    asyncio.run(main())
