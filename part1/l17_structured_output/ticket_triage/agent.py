"""Structured output: the agent must reply with a Ticket."""
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field


class Ticket(BaseModel):
    category: Literal["billing", "technical", "account",
                      "other"]
    priority: Literal["low", "medium", "high"]
    summary: str = Field(description="One short sentence.")
    needs_human: bool = Field(
        description="True if a person must act.")


root_agent = Agent(
    name="ticket_triage",
    model="gemini-2.5-flash",
    instruction=(
        "Read the customer's message and fill in a support "
        "ticket. High priority means money lost or service "
        "fully down."
    ),
    output_schema=Ticket,
    output_key="ticket",   # also saved in state["ticket"]
)
