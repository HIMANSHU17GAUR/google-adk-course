"""Three ways a node hands data on: output, message, state."""
from google.adk import Agent, Event, Workflow
from pydantic import BaseModel


class Parcel(BaseModel):
    parcel_id: str
    city: str
    eta_days: int


def lookup(node_input: str):
    pid = node_input.strip().upper()
    yield Event(message=f"Looking up {pid}...")   # user sees
    yield Event(state={"last_parcel": pid})       # remembered
    yield Event(output=Parcel(                    # next node
        parcel_id=pid, city="Pune", eta_days=2))


writer = Agent(
    name="writer",
    model="gemini-3.1-flash-lite",
    input_schema=Parcel,   # the node input, checked
    instruction="You receive a Parcel. Write one friendly "
                "line: where it is going and when it "
                "arrives.",
)

root_agent = Workflow(
    name="parcel_flow",
    edges=[("START", lookup, writer)],
)
