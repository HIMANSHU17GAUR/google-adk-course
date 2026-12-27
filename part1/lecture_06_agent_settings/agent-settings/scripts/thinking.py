"""How much should the agent think? Two planners, and no planner."""

import asyncio
import time

from google.adk.agents import Agent
from google.adk.planners import BuiltInPlanner, PlanReActPlanner
from google.genai import types

from scripts.helper import MODEL, ask

QUESTION = """Three invoices: 1,249.50 EUR due on 7 January, 833.00 EUR due on
5 January, 327.25 EUR due on 1 January. We have 1,700 EUR until 10 January.
Which invoices do we pay, so that we use as much of the money as possible?"""


def level(name: str) -> BuiltInPlanner:
    return BuiltInPlanner(thinking_config=types.ThinkingConfig(thinking_level=name))


PLANNERS = {
    "no planner": None,
    "thinking LOW": level("LOW"),
    "thinking HIGH": level("HIGH"),
    "PlanReAct": PlanReActPlanner(),
}


async def main():
    for name, planner in PLANNERS.items():
        agent = Agent(name="planner_test", model=MODEL, planner=planner)
        start = time.time()
        answer, session = await ask(agent, QUESTION)
        usage = session.events[-1].usage_metadata
        print(f"--- {name}: {time.time() - start:.1f} s, thinking "
              f"{usage.thoughts_token_count or 0}, answer {usage.candidates_token_count} tokens")
        print(" ".join(answer.split())[:330])


asyncio.run(main())
