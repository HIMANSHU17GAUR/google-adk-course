"""The refund workflow, ready for Agent Runtime."""
from google.adk import Agent, Event, Workflow
from google.adk.models import Gemini
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel

AUTO_LIMIT = 2000

# Agent Runtime runs in a region (for example us-central1),
# but Gemini 3 models are served from the global endpoint.
MODEL = Gemini(model="gemini-3.1-flash-lite",
               client_kwargs={"enterprise": True,
                              "location": "global"})


class Refund(BaseModel):
    order_id: str
    amount: int
    reason: str


reader = Agent(
    name="reader",
    model=MODEL,
    instruction="Read the refund request. Amounts in rupees.",
    output_schema=Refund,
)


def policy(node_input: Refund):
    if node_input.amount <= 0:
        return Event(output=node_input.model_dump(),
                     route="invalid")
    small = node_input.amount <= AUTO_LIMIT
    return Event(output=node_input.model_dump(),
                 route="auto" if small else "review")


def auto(node_input: dict):
    return Event(message=f"Refund of Rs {node_input['amount']}"
                         f" for {node_input['order_id']} approved.")


def review(node_input: dict):
    return Event(message=f"Refund for {node_input['order_id']}"
                         " sent to a person for review.")


def invalid(node_input: dict):
    return Event(message="Sorry, that refund is not valid.")


root_agent = Workflow(
    name="refund_cloud",
    edges=[("START", reader, policy),
           (policy, {"auto": auto, "review": review,
                     DEFAULT_ROUTE: invalid})],
)
