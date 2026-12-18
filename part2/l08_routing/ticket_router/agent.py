"""An LLM labels the ticket; plain code picks the route."""
from typing import Literal

from google.adk import Agent, Event, Workflow
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel


class Label(BaseModel):
    team: Literal["billing", "tech", "delivery", "other"]
    urgent: bool


label = Agent(
    name="label",
    model="gemini-3.1-flash-lite",
    instruction="Label this support message. Urgent means "
                "money lost, or the service is down.",
    output_schema=Label,
)


def router(node_input: dict):
    """Code decides: the rules are easy to read and test."""
    routes = [node_input["team"]]
    if node_input["urgent"]:
        routes.append("page")   # two routes: run both
    return Event(output=node_input, route=routes)


def billing(node_input: dict):
    return Event(message="Billing team: refund check opened.")


def tech(node_input: dict):
    return Event(message="Tech team: ticket created.")


def page(node_input: dict):
    return Event(message="URGENT: on-call engineer paged.")


def human(node_input: dict):
    team = node_input["team"]
    return Event(message=f"No rule for {team}: human queue.")


root_agent = Workflow(
    name="ticket_router",
    edges=[
        ("START", label, router),
        (router, {"billing": billing, "tech": tech,
                  "page": page, DEFAULT_ROUTE: human}),
    ],
)
