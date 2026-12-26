"""A small process with fixed steps: check the days, ask the manager, write the answer."""
from google.adk import Workflow
from google.adk.agents import Agent
from google.adk.events import RequestInput
from pydantic import BaseModel


class Leave(BaseModel):
    name: str
    days: int


read_request = Agent(
    name="read_request",
    model="gemini-3.8-flash",
    instruction="Read the name of the person and the number of days from the message.",
    output_schema=Leave,
)


def check_days(node_input: Leave):
    """More than ten days need a yes from the manager."""
    if node_input.days > 10:
        yield RequestInput(message=f"{node_input.name} wants {node_input.days} days. Do you say yes or no?")
    else:
        yield "yes"


write_answer = Agent(
    name="write_answer",
    model="gemini-3.8-flash",
    instruction="The decision about the leave is in the message. Write one friendly sentence to the employee.",
)

root_agent = Workflow(name="leave_flow", edges=[("START", read_request, check_days, write_answer)])
