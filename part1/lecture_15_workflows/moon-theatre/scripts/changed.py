"""Monday: a question is open. In the night, somebody changes the plan. Tuesday: Grace says yes."""

import asyncio

from google.adk import Event, Workflow
from google.adk.events import RequestInput
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node

from scripts.helper import Desk


def price(node_input): return Event(output=960, state={"euros": 960})
def with_delivery(node_input: int): return Event(output=node_input + 1000, state={"euros": node_input + 1000})
def ask(euros: int):
    yield RequestInput(message=f"Grace, may I pay {euros} euros?", response_schema=bool)
def pay(euros: int): return Event(message=f"Paid: {euros} euros.")


MONDAY = [("START", price, ask, pay)]
TUESDAY = {
    "nothing has changed": MONDAY,
    "a new step before the question": [("START", price, with_delivery, ask, pay)],
    "and the question has a new name": [("START", price, with_delivery, node(ask, name="ask_again"), pay)],
}


async def main():
    for title, edges in TUESDAY.items():
        sessions = InMemorySessionService()
        monday = await Desk(Workflow(name="plan", edges=MONDAY), sessions, "S-310").send("go")
        tuesday = await Desk(Workflow(name="plan", edges=edges), sessions, "S-310").reply(monday.question, True)
        print(f"\nTuesday: {title}")
        print("   Monday's question:", monday.question.args["message"], "Yes!")
        print("   The plan:", tuesday.question.args["message"] if tuesday.question else tuesday.text)


asyncio.run(main())
