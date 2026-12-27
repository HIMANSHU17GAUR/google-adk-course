"""The help desk of a company that rents coffee machines to offices."""

from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

MACHINES = {
    "K-104": {"city": "Leeds", "last_service": "2026-10-02", "error": "E07"},
    "K-207": {"city": "Berlin", "last_service": "2026-08-20", "error": "E12"},
    "K-311": {"city": "Pune", "last_service": "2025-09-15", "error": None},
    "K-502": {"city": "Leeds", "last_service": "2026-11-11", "error": "E31"},
}
ERRORS = {
    "E07": "The water tank is empty. The customer can fill it.",
    "E12": "The pump is broken. Only a technician can repair it.",
    "E31": "The heater is too hot. Danger. Pull the plug.",
}


def get_machine(machine_id: str) -> dict:
    """Looks up one coffee machine: city, date of the last service, error.

    Args:
        machine_id: The number on the back of the machine, for example K-104.
    """
    machine = MACHINES.get(machine_id.upper())
    if not machine:
        return {"problem": f"There is no machine {machine_id}."}
    meaning = ERRORS.get(machine["error"], "no error")
    return {"machine": machine_id, **machine, "meaning": meaning}


class Decision(BaseModel):
    next_step: Literal["customer", "technician", "emergency", "supplies",
                       "billing", "ask_back"]
    text: str = Field(description="The answer for the customer, max 30 words")


INSTRUCTION = """You are the help desk of a company that rents coffee machines.
Today is 28 December 2026. Always look up the machine if a number is given.

Choose the next step:
- emergency: smoke, fire, a burning smell, or a danger in the machine data
- technician: the machine is broken, or the last service is older than 12 months,
  or the same small error comes back three times
- customer: the customer can fix it alone. Say how.
- supplies: beans, cups, milk
- billing: invoices and payments
- ask_back: the number of the machine is missing or unknown

Never promise a time or a price."""

root_agent = Agent(
    name="help_desk",
    model="gemini-3.8-flash",
    description="Answers customers who have a problem with a rented coffee machine.",
    instruction=INSTRUCTION,
    tools=[get_machine],
    output_schema=Decision,
)
