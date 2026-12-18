"""Small expenses pass; big ones wait for a manager."""
from google.adk import Agent, Event, Workflow
from google.adk.events import RequestInput
from pydantic import BaseModel

LIMIT = 2000                  # rupees: auto-approved below


class Expense(BaseModel):
    employee: str
    amount: int
    purpose: str


class Decision(BaseModel):
    approve: bool
    note: str = ""


read = Agent(
    name="read",
    model="gemini-3.1-flash-lite",
    instruction="Read the expense claim.",
    output_schema=Expense,
)


def policy(node_input: Expense):
    route = "auto" if node_input.amount <= LIMIT else "ask"
    return Event(output=node_input.model_dump(), route=route)


def ask_manager(node_input: dict):
    yield Event(state={"expense": node_input})
    yield RequestInput(
        message=f"{node_input['employee']} claims Rs "
                f"{node_input['amount']} for "
                f"{node_input['purpose']}. Approve?",
        payload=node_input,        # data for the approver UI
        response_schema=Decision,  # the answer's shape
    )


def decide(node_input: dict, expense: dict):
    ok = node_input.get("approve")
    word = "Approved" if ok else "Rejected"
    note = node_input.get("note") or ""
    return Event(message=f"{word}: Rs {expense['amount']} "
                         f"for {expense['employee']}. {note}")


def auto(node_input: dict):
    return Event(message=f"Auto-approved: Rs "
                         f"{node_input['amount']}.")


root_agent = Workflow(
    name="expense_approval",
    edges=[("START", read, policy),
           (policy, {"auto": auto, "ask": ask_manager}),
           (ask_manager, decide)],
)
