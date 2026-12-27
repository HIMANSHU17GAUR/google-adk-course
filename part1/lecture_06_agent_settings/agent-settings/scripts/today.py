"""The model does not know which day it is."""

import asyncio
from datetime import date

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

RULE = "Is this invoice late? Answer with yes or no, and one short reason."


def with_date(context) -> str:
    """ADK calls this function before each question to the model."""
    return f"{RULE}\nToday is {date.today():%A, %d %B %Y}."


async def main():
    for name, instruction in {"text": RULE, "function": with_date}.items():
        agent = Agent(name="late_check", model=MODEL, instruction=instruction)
        for due in ("20 December 2026", "9 January 2027"):
            answer, _ = await ask(agent, f"Invoice BP-3102, pay until {due}.")
            print(f"{name:9} {due:17} -> {answer.strip()}")


asyncio.run(main())
