"""Python parts for root_agent.yaml. No root_agent here."""
from typing import Literal

from google.adk import Event
from pydantic import BaseModel


class Label(BaseModel):
    team: Literal["billing", "tech", "other"]
    urgent: bool


def router(node_input: dict):
    return Event(output=node_input, route=node_input["team"])


def billing(node_input: dict):
    return Event(message="Billing team: refund check opened.")


def tech(node_input: dict):
    urgent = " URGENT." if node_input["urgent"] else ""
    return Event(message="Tech team: ticket created."
                 + urgent)


def human(node_input: dict):
    return Event(message="Human queue.")
