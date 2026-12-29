"""Something is missing in the order. An agent asks back. And then we find out that it has forgotten something."""

import asyncio

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel

from scripts.helper import Desk


class Order(BaseModel):
    adults: int
    children: int
    evening: str


def show_messages(callback_context, llm_request):
    print("   The agent sees:", [content.parts[0].text for content in llm_request.contents if content.role == "user"])


clerk = Agent(
    name="clerk", model="gemini-3.5-flash-lite", mode="task", output_schema=Order, before_model_callback=show_messages,
    instruction="Somebody wants tickets for the Moon Theatre. We need to know: how many adults, how many children, and which evening, "
                "Friday or Saturday. Ask for what is missing, one short question at a time. Don't guess.")


def letter_box(node_input: str) -> str:
    return node_input                       # this step does nothing. But it's done, so it never runs again


def price(node_input: Order):
    return Event(message=f"{node_input.adults} + {node_input.children}, {node_input.evening}: {node_input.adults * 18 + node_input.children * 9.5:.2f} euros.")


async def main():
    for title, edges in (("The agent is the first step", [("START", clerk, price)]), ("A letter box in front of it", [("START", letter_box, clerk, price)])):
        print(f"\n===== {title}")
        desk = Desk(Workflow(name="tickets", edges=edges))
        for customer in ("Tickets for me and my two kids, please.", "Only one adult. On Saturday."):
            print("Customer:", customer)
            print("   Theatre:", (await desk.send(customer)).text)


asyncio.run(main())
