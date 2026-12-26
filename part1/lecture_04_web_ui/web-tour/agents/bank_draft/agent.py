from google.adk.agents import Agent

from .tools import get_balance

root_agent = Agent(
    name="bank_draft",
    model="gemini-3.8-flash",
    description="The first try of the bank assistant.",
    instruction=(
        "You help the employees of a bank.\n"
        "Use get_balance for every question about a balance. "
        "Answer only with the amount."
    ),
    tools=[get_balance],
)
