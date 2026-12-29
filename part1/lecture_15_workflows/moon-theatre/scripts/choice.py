"""Not only yes or no: three answers. And what happens if somebody answers something else?"""

import asyncio
from typing import Literal

from google.adk import Event, Workflow
from google.adk.events import RequestInput
from pydantic import BaseModel

from scripts.helper import Desk


class Answer(BaseModel):
    what: Literal["pay", "wait a week", "call them"]


def ask(node_input):
    yield RequestInput(message="Grace, the coats came too late. What do we do?", response_schema=Answer)


def answer(node_input: Answer):
    return Event(route=node_input.what)


def pay(node_input): return Event(message="Paid.")
def wait(node_input): return Event(message="It's in the calendar for next week.")
def call(node_input): return Event(message="Here is the phone number of Stitch and Co.")


PLAN = Workflow(name="late", edges=[("START", ask, answer), (answer, {"pay": pay, "wait a week": wait, "call them": call})])


async def main():
    for grace in ("wait a week", "call them", "no idea"):
        desk = Desk(PLAN)
        question = (await desk.send("go")).question
        print(f"\nGrace: {grace}")
        try:
            print("  ", (await desk.reply(question, {"what": grace})).text)
        except Exception as error:
            print("  ", type(error).__name__, " ".join(str(error).split())[:180])
            again = await desk.reply(question, {"what": "pay"})
            print("   Grace again: pay ->", again.text or "nothing happens")


asyncio.run(main())
