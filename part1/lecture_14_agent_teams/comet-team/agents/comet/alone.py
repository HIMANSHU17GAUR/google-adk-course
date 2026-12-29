"""The same company, but one agent does everything."""

from google.adk.agents import Agent

from .team import SMALL, STYLE
from .tools import BILLING, CONTRACTS, LOGIN, TECHNICAL

alone = Agent(
    name="alone", model=SMALL, tools=BILLING + TECHNICAL + CONTRACTS + LOGIN,
    instruction="You are the help desk of Comet, an internet company. Bills and money back: look at the invoices first. "
                "Slow or no internet: measure the line first, then help. New plans, contracts and moving. Lost passwords." + STYLE)
