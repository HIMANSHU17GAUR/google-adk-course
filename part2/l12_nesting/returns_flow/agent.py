"""One small workflow, reused inside a bigger one."""
import re

from google.adk import Event, Workflow


def find_pin(node_input: str):
    match = re.search(r"\b\d{6}\b", node_input)
    return match.group(0) if match else ""


def check_pin(node_input: str):
    served = {"110041", "400001", "560001"}
    return {"pin": node_input, "served": node_input in served}


pin_check = Workflow(              # reusable building block
    name="pin_check",
    edges=[("START", find_pin, check_pin)],
)


def plan_pickup(node_input: dict):
    if not node_input["served"]:
        return Event(message="Sorry, no pickup at that "
                             "PIN code. Please post it.")
    pin = node_input["pin"]
    return Event(message=f"Pickup booked at {pin}, "
                         "tomorrow 10 to 1.")


root_agent = Workflow(
    name="returns_flow",
    edges=[("START", pin_check, plan_pickup)],
)
