from google.adk.agents import Agent

from .tools import get_balance, get_card_limit, get_exchange_rate

root_agent = Agent(
    name="bank_agent",
    model="gemini-3.8-flash",
    description="Answers questions about bank accounts and exchange rates.",
    instruction=(
        "You help the employees of a bank.\n"
        "Use get_balance for every question about a balance. "
        "Use get_card_limit for every question about a credit card. "
        "Use get_exchange_rate when somebody asks for another currency.\n"
        "Never guess a number. Answer in one or two short sentences."
    ),
    tools=[get_balance, get_exchange_rate, get_card_limit],
)
