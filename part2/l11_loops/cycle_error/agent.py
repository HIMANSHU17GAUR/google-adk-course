"""A loop with no exit condition."""
from google.adk import Workflow


def step_a(node_input: str):
    return node_input


def step_b(node_input: str):
    return node_input


root_agent = Workflow(
    name="cycle_error",
    edges=[("START", step_a, step_b),
           (step_b, step_a)],     # no route: loops forever
)
