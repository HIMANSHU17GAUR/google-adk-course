"""One front desk, and four specialists."""

from google.adk.agents import Agent

from .tools import BILLING, CONTRACTS, LOGIN, TECHNICAL

SMALL = "gemini-3.5-flash-lite"
STYLE = " Answer in one or two short sentences."

billing = Agent(
    name="billing", model=SMALL, tools=BILLING,
    description="Invoices, payments, and money back. Words of customers: my bill is wrong, I paid twice. Not for prices of new plans.",
    instruction="You are the billing department of Comet, an internet company. Look at the invoices first." + STYLE)

technical = Agent(
    name="technical", model=SMALL, tools=TECHNICAL,
    description="Slow internet, no internet, router, wifi, technician. Words of customers: it doesn't work, it's so slow. Not for passwords.",
    instruction="You are the technical help of Comet, an internet company. Measure the line first, then help." + STYLE)

contracts = Agent(
    name="contracts", model=SMALL, tools=CONTRACTS,
    description="New plans, change or end a contract, move to a new home. Words of customers: I'm moving, is there something cheaper?",
    instruction="You are the contract department of Comet, an internet company." + STYLE)

login = Agent(
    name="login", model=SMALL, tools=LOGIN,
    description="Passwords and access to the Comet account. Words of customers: I can't get in, I forgot my password.",
    instruction="You help customers of Comet, an internet company, who can't log in." + STYLE)

front_desk = Agent(
    name="front_desk", model=SMALL, sub_agents=[billing, technical, contracts, login],
    instruction="You are the front desk of Comet, an internet company. Say hello, answer small talk, "
                "and send every other question to the right department. You don't know prices, invoices or lines." + STYLE)
