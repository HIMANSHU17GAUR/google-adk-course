"""A read-only help agent for staff: answers questions about
the store's policies from one fixed text. No customer data,
no actions. Module 13's low-risk example."""
from google.adk import Agent
from google.adk.apps import App

from .agent_v2 import MODEL

POLICIES = """\
Returns: within 7 days of delivery, unused, in the box.
Refunds: to the original payment method in 5 working days.
Delivery: 2 to 5 working days, free above Rs 499."""


def store_policies() -> dict:
    """The store's customer policies, as published."""
    return {"policies": POLICIES}


root_agent = Agent(
    name="policy_help", model=MODEL,
    instruction="Answer staff questions about the store's "
    "policies using only store_policies. Two sentences.",
    tools=[store_policies])

app = App(name="policy_help", root_agent=root_agent)
