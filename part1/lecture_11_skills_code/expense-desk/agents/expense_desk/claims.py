"""The two tools for a report. They are locked away, until the skill expense-report is open."""

import hashlib
import json
from decimal import Decimal
from pathlib import Path

from google.adk.tools import ToolContext
from pydantic import BaseModel, Field

SENT = Path(__file__).parents[2] / "sent"


class Cost(BaseModel):
    date: str = Field(description="For example 2027-01-14")
    what: str
    paid: float = Field(description="Euros on the receipt")
    back: float = Field(description="Euros that Paper Boat pays back, 0 if private")
    rule: str = Field(description="For example: food, rule 1")


def save_draft(trip: str, costs: list[Cost], tool_context: ToolContext) -> dict:
    """Saves the draft of the expense report, and adds it up. Send all costs of the trip, also the private ones."""
    costs = [Cost.model_validate(cost) for cost in costs]
    for cost in costs:
        if not 0 <= cost.back <= cost.paid:
            return {"error": f"{cost.what}: we never pay back more than the receipt says, and never less than 0."}
    paid = sum(Decimal(str(cost.paid)) for cost in costs)
    back = sum(Decimal(str(cost.back)) for cost in costs)
    draft = {"name": tool_context.state["name"], "trip": trip, "costs": [cost.model_dump() for cost in costs],
             "total_paid": f"{paid:.2f}", "total_back": f"{back:.2f}", "needs_iris": paid > 500}
    draft["number"] = hashlib.sha256(json.dumps(draft, sort_keys=True).encode()).hexdigest()[:8]
    tool_context.state["draft"] = draft
    return draft


def send_claim(tool_context: ToolContext) -> dict:
    """Sends the saved draft to the finance team. It needs no input: it sends exactly the saved draft."""
    draft = tool_context.state.get("draft")
    if not draft:
        return {"error": "There is no draft. Use save_draft first."}
    if not tool_context.tool_confirmation:
        tool_context.state["asked_for"] = draft["number"]
        tool_context.request_confirmation(
            hint=f"Send the claim for {draft['trip']}? {draft['name']} gets {draft['total_back']} euros."
                 + (" Iris has to say yes, too." if draft["needs_iris"] else ""))
        tool_context.actions.skip_summarization = True      # the model says nothing before the yes
        return {"status": "waiting for the yes"}
    if not tool_context.tool_confirmation.confirmed:
        return {"status": "not sent"}
    if tool_context.state.get("asked_for") != draft["number"]:
        return {"error": "The draft has changed after the question. Call send_claim again."}
    SENT.mkdir(exist_ok=True)
    file = SENT / f"{draft['number']}.json"
    if file.exists():
        return {"error": "This claim was already sent."}
    file.write_text(json.dumps(draft, indent=2, ensure_ascii=False))
    return {"status": "sent", "number": draft["number"], "goes_to": "Iris" if draft["needs_iris"] else "Nora"}
