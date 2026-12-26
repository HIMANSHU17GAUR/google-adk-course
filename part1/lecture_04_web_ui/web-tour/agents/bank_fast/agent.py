from google.adk.agents import Agent

from .tools import get_exchange_rate

root_agent = Agent(
    name="bank_fast",
    model="gemini-3.8-flash",
    description="Answers questions about exchange rates, and saves the rates.",
    instruction=(
        "You help the employees of a bank.\n"
        "Use get_exchange_rate for every question about another currency.\n"
        "Never guess a number. Answer in one short sentence."
    ),
    tools=[get_exchange_rate],
)
