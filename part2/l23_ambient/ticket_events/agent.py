"""Runs on events, not chats: triage new support tickets."""
import json
from pathlib import Path
from typing import Literal

from google.adk import Agent, Context, Event, Workflow
from pydantic import BaseModel

DONE = Path(__file__).parent.parent / "processed.json"


class Triage(BaseModel):
    team: Literal["billing", "tech", "other"]
    urgent: bool


def unpack(node_input: str, ctx: Context):
    event = json.loads(node_input)  # {"data", "attributes"}
    d = ctx.state.get("trigger_delivery", {})
    key = f"{d.get('subscription')}/{d.get('id')}"
    return Event(output=event["data"]["text"],
                 state={"ticket": event["data"], "key": key})


triage = Agent(
    name="triage",
    model="gemini-3.1-flash-lite",
    instruction="Triage this support ticket. Urgent means "
                "money lost or the service is down.",
    output_schema=Triage,
)


def file_ticket(node_input: Triage, ticket: dict,
                key: str):
    seen = {}
    if DONE.exists():
        seen = json.loads(DONE.read_text())
    if key in seen:                      # a redelivery
        print(f"  [agent] {ticket['id']}: duplicate, skip")
        return Event(message="duplicate")
    seen[key] = {"id": ticket["id"],
                 **node_input.model_dump()}
    DONE.write_text(json.dumps(seen, indent=1))
    print(f"  [agent] {ticket['id']} -> {node_input.team}, "
          f"urgent={node_input.urgent}")  # alert stand-in
    return Event(message="filed")


root_agent = Workflow(
    name="ticket_events",
    edges=[("START", unpack, triage, file_ticket)],
)
