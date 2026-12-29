"""Thirty customers at the same time. Does anybody get the answer of somebody else?"""

import asyncio
import time
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools import ToolContext

from scripts.helper import Chat
from scripts.storage import storage


def remember(number: int, tool_context: ToolContext) -> str:
    """Saves the number of the order."""
    tool_context.state["order"] = number
    return "saved"


agent = Agent(name="desk", model="gemini-3.5-flash-lite", tools=[remember],
              instruction="If somebody says an order number, save it. Answer in one short sentence.")


async def customer(sessions, number):
    chat = Chat(agent, sessions, f"customer-{number}")
    await chat.say(f"My order is {number}.")
    answer = (await chat.say("What is the number of my order? Only the number.")).text
    return str(number) in answer and (await chat.session()).state["order"] == number


async def main():
    Path("crowd.db").unlink(missing_ok=True)
    sessions, start = storage("file", "crowd.db"), time.perf_counter()
    right = await asyncio.gather(*(customer(sessions, number) for number in range(2001, 2031)))
    print(f"{len(right)} customers, {sum(right)} with their own number, {time.perf_counter() - start:.1f} seconds together")


if __name__ == "__main__":
    asyncio.run(main())
