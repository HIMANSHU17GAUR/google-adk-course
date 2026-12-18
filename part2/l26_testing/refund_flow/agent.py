"""A refund workflow built so that it is easy to test."""
from google.adk import Agent, Event, Workflow
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel

AUTO_LIMIT = 2000


class Refund(BaseModel):
    order_id: str
    amount: int
    reason: str


def policy(node_input: Refund) -> Event:
    """Pure rules: easy to unit test."""
    if node_input.amount <= 0:
        return Event(output=node_input.model_dump(),
                     route="invalid")
    small = node_input.amount <= AUTO_LIMIT
    return Event(output=node_input.model_dump(),
                 route="auto" if small else "review")


def auto(node_input: dict):
    amount = node_input["amount"]
    order = node_input["order_id"]
    return Event(message=f"Refund of Rs {amount} for "
                         f"{order} approved.")


def review(node_input: dict):
    order = node_input["order_id"]
    return Event(message=f"Refund for {order} sent to a "
                         "person for review.")


def invalid(node_input: dict):
    return Event(message="Sorry, that refund is not valid.")


def build(reader) -> Workflow:
    """The AI step is passed in, so tests can swap it."""
    return Workflow(
        name="refund_flow",
        edges=[("START", reader, policy),
               (policy, {"auto": auto, "review": review,
                         DEFAULT_ROUTE: invalid})],
    )


reader = Agent(
    name="reader",
    model="gemini-3.1-flash-lite",
    instruction="Read the refund request. Amounts in rupees.",
    output_schema=Refund,
)

root_agent = build(reader)
