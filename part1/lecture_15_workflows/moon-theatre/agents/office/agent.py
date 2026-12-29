"""A free agent for the talk, and a fixed plan for the money. The workflow is one of its tools."""

from google.adk import Agent, Workflow
from pydantic import BaseModel

try:
    from ..invoices.bank import BOOK
    from ..invoices.data import PAID, SUPPLIERS
except ImportError:                          # ADK Web starts inside the folder agents
    from invoices.bank import BOOK
    from invoices.data import PAID, SUPPLIERS


class Number(BaseModel):
    number: str


def in_the_book(node_input: Number) -> str:
    return node_input.number.strip().upper()


def look(node_input: str) -> dict:
    paid = node_input in PAID or node_input in [number for number, _ in BOOK]
    return {"invoice": node_input, "paid": paid, "say": "It is paid." if paid else "It isn't paid yet. Grace knows more, extension 12."}


find_invoice = Workflow(
    name="find_invoice", description="Finds out if the theatre has paid an invoice. Needs the number of the invoice.",
    input_schema=Number, edges=[("START", in_the_book, look)])

root_agent = Agent(
    name="office", model="gemini-3.5-flash-lite", tools=[find_invoice],
    instruction=f"You answer the phone in the office of the Moon Theatre. Our suppliers: {', '.join(SUPPLIERS)}. "
                "They ask about their invoices. Ask for the number, look it up, and say only what the tool says. One or two sentences.")
