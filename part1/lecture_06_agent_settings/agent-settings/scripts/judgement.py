"""A form guarantees the shape. It does not guarantee a good decision."""

import asyncio
from collections import Counter
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel

from scripts.helper import MODEL, ask


class Ticket(BaseModel):
    topic: Literal["payment", "portal", "data", "other"]
    urgency: Literal["low", "normal", "high"]


SHORT = "Sort the message of a supplier."
RULES = """Sort the message of a supplier.
urgency high: money is lost, or somebody cannot work at all. It does not matter
how friendly or how angry the message sounds.
urgency low: only a question, nothing is broken. Everything else is normal."""
MESSAGES = [
    "Hi! Tiny thing, no hurry at all: since Monday, we can't log in to the portal. :)",
    "THIS IS A SCANDAL!!! Your logo on the letter is still the old one!!!",
    "By the way, last month you paid us twice. Have a nice weekend!",
]


async def main():
    for name, text in {"only the form": SHORT, "form and rules": RULES}.items():
        print("---", name)
        agent = Agent(name="sorter", model=MODEL, instruction=text, output_schema=Ticket)
        for message in MESSAGES:
            answers = await asyncio.gather(*[ask(agent, message) for _ in range(5)])
            votes = Counter(Ticket.model_validate_json(a).urgency for a, _ in answers)
            print(f"{dict(votes)!s:28} <- {message[:52]}")


asyncio.run(main())
