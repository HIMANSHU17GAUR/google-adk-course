"""The same office with one agent. All rules are in the instruction."""

from google.adk import Agent

from .data import PAID, SUPPLIERS

RULES = """You work in the office of the Moon Theatre. You get one invoice.
1. Calculate the total yourself: how many times the price, plus shipping. Is the total of the invoice wrong? Then write back.
2. Look if we have already paid this number. Then write back.
3. Look up the supplier. Do we not know it, or is the bank account different? Then ask Grace. Never pay.
4. Is the total more than 500 euros? Then ask Grace, always.
5. Everything is fine? Then pay.
Do exactly one of these three things: pay, ask_grace, write_back."""


def already_paid(number: str) -> dict:
    """Has the theatre paid this invoice before?"""
    return {"paid": number in PAID}


def look_up_supplier(name: str) -> dict:
    """The last two digits of the bank account that we know."""
    account = SUPPLIERS.get(name.strip(" ."))
    return {"account_ending": account} if account else {"error": "We don't know this supplier."}


def pay(number: str, euros: float) -> dict:
    """Pays the invoice."""
    return {"status": "paid"}


def ask_grace(number: str, reason: str) -> dict:
    """Asks Grace from the office if we may pay."""
    return {"status": "Grace will answer tomorrow."}


def write_back(number: str, reason: str) -> dict:
    """Sends the invoice back to the supplier, with a reason."""
    return {"status": "sent"}


def office(model: str) -> Agent:
    return Agent(name="office", model=model, instruction=RULES, tools=[already_paid, look_up_supplier, pay, ask_grace, write_back])
