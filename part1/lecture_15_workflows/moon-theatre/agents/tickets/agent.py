"""The first workflow: the model reads, and the code calculates."""

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel


class Order(BaseModel):
    adults: int
    children: int


read = Agent(
    name="read", model="gemini-3.5-flash-lite", output_schema=Order,
    instruction="How many tickets does the customer want for adults, and how many for children?")


def price(node_input: Order) -> float:
    return node_input.adults * 18 + node_input.children * 9.5


def tell(node_input: float):
    return Event(message=f"That's {node_input:.2f} euros. See you at the Moon Theatre!")


root_agent = Workflow(name="tickets", edges=[("START", read, price, tell)])
