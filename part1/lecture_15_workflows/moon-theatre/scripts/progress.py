"""One step that takes some time. It tells the customer what it is doing."""

import asyncio

from google.adk import Event, Workflow

from scripts.helper import Desk


async def seats(node_input: str):
    yield Event(message="I'm looking at the first row ...")
    await asyncio.sleep(1)
    yield Event(message="Full. I'm looking at the second row ...")
    await asyncio.sleep(1)
    yield Event(output=["2-7", "2-8"])          # only this one goes to the next step


def book(node_input: list[str]):
    return Event(message=f"I've found something: {' and '.join(node_input)}.")


asyncio.run(Desk(Workflow(name="seats", edges=[("START", seats, book)]), show=True).send("Two seats next to each other, please."))
