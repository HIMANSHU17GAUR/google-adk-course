"""Two branches, no join: two final outputs."""
from google.adk import Workflow


def upper(node_input: str):
    return node_input.upper()


def length(node_input: str):
    return len(node_input)


root_agent = Workflow(
    name="two_ends",
    edges=[("START", (upper, length))],
)
