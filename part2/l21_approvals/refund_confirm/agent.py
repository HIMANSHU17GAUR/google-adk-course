"""A node that asks for confirmation only for big refunds."""
from google.adk import Event, Workflow
from google.adk.workflow import node


def needs_ok(node_input: dict) -> bool:
    return node_input["amount"] > 5000   # small: no question


@node(require_confirmation=needs_ok, rerun_on_resume=True)
def refund(node_input: dict):
    return {"refunded": node_input["amount"],
            "order": node_input["order"]}


def parse(node_input: str):
    order, amount = node_input.split()
    return {"order": order, "amount": int(amount)}


def report(node_input: dict):
    if "error" in node_input:
        return Event(message="Refund cancelled by approver.")
    amount = node_input["refunded"]
    order = node_input["order"]
    return Event(message=f"Refunded Rs {amount} for {order}.")


root_agent = Workflow(
    name="refund_confirm",
    edges=[("START", parse, refund, report)],
)
