"""A mistake that ADK catches before anything runs."""
from google.adk import Workflow
from google.adk.workflow import node


def greet(node_input: str):
    return f"Hello {node_input}"


root_agent = Workflow(
    name="cafe_broken",
    edges=[("START", node(greet, name="greet-user"))],
)
