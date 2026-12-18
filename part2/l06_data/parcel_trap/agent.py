"""The placeholder trap: {city} is read from STATE."""
from google.adk import Agent, Event, Workflow


def lookup(node_input: str):
    return Event(output={"city": "Pune", "eta_days": 2})


writer = Agent(
    name="writer",
    model="gemini-3.1-flash-lite",
    instruction="Say: your parcel reaches {city} "
                "in {eta_days} days.",
)

root_agent = Workflow(
    name="parcel_trap",
    edges=[("START", lookup, writer)],
)
