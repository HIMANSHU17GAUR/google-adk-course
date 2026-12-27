"""The new model works in the shadow: it gets every ticket, but no customer sees its answer."""

import asyncio
import json

from agents.help_desk.agent import root_agent
from scripts.helper import ask

OLD, NEW = "gemini-3.8-flash", "gemini-3.5-flash-lite"
TICKETS = [
    "K-104 shows E07. What can I do?",
    "K-104 shows E07 for the third time today!",
    "K-502 smells burnt.",
    "K-311 tastes burnt since Monday, but there is no error.",
    "We need cups, and the last invoice is wrong.",
]
waiting = set()


async def decide(model: str, ticket: str) -> str:
    try:
        result = await ask(root_agent.clone(update={"model": model}), ticket)
        return json.loads(result.text)["next_step"]
    except Exception as error:
        return type(error).__name__


async def compare(ticket: str, old: str):
    new = await decide(NEW, ticket)
    sign = "same     " if new == old else "DIFFERENT"
    print(f"{sign}  old {old:11} new {new:11} {ticket[:46]}")


async def answer_customer(ticket: str) -> str:
    old = await decide(OLD, ticket)
    task = asyncio.create_task(compare(ticket, old))  # the customer does not wait for this
    waiting.add(task)
    task.add_done_callback(waiting.discard)
    return old


async def main():
    await asyncio.gather(*[answer_customer(ticket) for ticket in TICKETS])
    await asyncio.gather(*waiting)


asyncio.run(main())
