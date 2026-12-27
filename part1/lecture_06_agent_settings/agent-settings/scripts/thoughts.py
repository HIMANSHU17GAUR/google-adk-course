"""Look into the head: a summary of what the model was thinking."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.planners import BuiltInPlanner
from google.genai import types

from scripts.helper import MODEL, ask

agent = Agent(
    name="invoice_agent",
    model=MODEL,
    instruction="Is this invoice okay? Answer with yes or no, and one short reason.",
    planner=BuiltInPlanner(
        thinking_config=types.ThinkingConfig(include_thoughts=True)
    ),
)


async def main():
    text = Path("data/invoices/05_wrong_sum.txt").read_text()
    answer, session = await ask(agent, text)
    for part in session.events[-1].content.parts:
        kind = "THOUGHT" if part.thought else "ANSWER "
        print(kind, " ".join((part.text or "").split())[:700], "\n")


asyncio.run(main())
