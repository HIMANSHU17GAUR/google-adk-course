"""Version 2: the same process as a workflow graph."""
from datetime import date, timedelta

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel

BALANCE = 5  # leave days left (a real app reads a database)


class LeaveRequest(BaseModel):
    start: date
    end: date


extract = Agent(
    name="extract",
    model="gemini-3.1-flash-lite",
    instruction="Find the leave start and end dates. "
                "The year is 2026.",
    output_schema=LeaveRequest,
)


def count_days(node_input: LeaveRequest):
    """Plain Python: count Monday to Friday."""
    day, days = node_input.start, 0
    while day <= node_input.end:
        days += day.weekday() < 5
        day += timedelta(days=1)
    return days


def decide(node_input: int):
    if node_input <= BALANCE:
        text = f"Approved: {node_input} working days."
    else:
        text = (f"Rejected: {node_input} working days, "
                f"only {BALANCE} left.")
    return Event(message=text)


root_agent = Workflow(
    name="leave_flow",
    edges=[("START", extract, count_days, decide)],
)
