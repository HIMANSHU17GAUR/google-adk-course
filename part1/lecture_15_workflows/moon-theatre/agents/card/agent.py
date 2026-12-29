"""A card payment at Harbour Bank: rules, a learned pattern, a model, and people. Everything is invented."""

import math

from google.adk import Agent, Event, Workflow
from google.adk.events import RequestInput
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel

from .pattern import WEIGHTS, strange


class Payment(BaseModel):
    customer: str = "Lena"
    shop: str
    euros: float
    hour: int
    country: str = "Austria"


LENA = {"usual_euros": 40, "home": "Austria", "limit": 2000}


def rules(node_input: Payment):
    """1. Normal code: the limit of the card. No discussion."""
    if node_input.euros > LENA["limit"]:
        return Event(route="no", output=f"{node_input.euros:.0f} euros is more than the limit of {LENA['limit']}.", state={"payment": node_input})
    return Event(route="ok", output=node_input, state={"payment": node_input})


def pattern(node_input: Payment):
    """2. The learned pattern: a number between 0 and 1."""
    number = strange([1.0, math.log(node_input.euros / LENA["usual_euros"]), float(node_input.hour < 6), float(node_input.country != LENA["home"])], WEIGHTS)
    return Event(route="fine" if number < 0.3 else "strange", output=f"{number:.2f}")


write = Agent(                                          # 3. The model: it only writes the words
    name="write", model="gemini-3.5-flash-lite",
    instruction="You write for Harbour Bank. We want to know if this payment is really from the customer: {payment}. "
                "Write one short, calm question that the customer can answer with yes or no. Never ask for a number, a code or a password.")


def ask(node_input: str):
    yield RequestInput(message=node_input, response_schema=bool)      # 4. A person decides


def answer(node_input: bool):
    return Event(route=node_input)


def pay(payment: Payment):
    return Event(message=f"Paid: {payment.euros:.2f} euros at {payment.shop}.")


def stop(payment: Payment):
    return Event(message=f"Not paid. The card is locked, and a colleague calls {payment.customer}.")


def refuse(node_input: str):
    return Event(message=f"Not paid: {node_input}")


root_agent = Workflow(name="card", input_schema=Payment, edges=[
    ("START", rules), (rules, {"ok": pattern, "no": refuse}),
    (pattern, {"fine": pay, DEFAULT_ROUTE: write}),
    (write, ask, answer), (answer, {True: pay, False: stop})])
