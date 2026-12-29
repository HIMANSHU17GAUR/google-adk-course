"""The steps of the office. Most of them are normal Python functions."""

from google.adk import Agent, Event
from google.adk.events import RequestInput
from google.adk.workflow import DEFAULT_ROUTE, JoinNode, RetryConfig, node
from pydantic import BaseModel

from .bank import transfer
from .data import LIMIT, PAID, SUPPLIERS

SMALL = "gemini-3.5-flash-lite"


class Line(BaseModel):
    what: str
    how_many: float
    price: float


class Invoice(BaseModel):
    supplier: str
    number: str
    lines: list[Line]
    shipping: float = 0
    total: float
    account_ending: str


class Answer(BaseModel):
    yes: bool
    why: str | None = None      # an empty field in a form comes as None


read = Agent(
    name="read", model=SMALL, output_schema=Invoice, output_key="invoice",
    instruction="Read this invoice. Write down only what is there. Don't calculate, and don't correct anything.")


# Three checks. They don't need each other, so they run at the same time.
def sum_check(node_input: Invoice) -> str:
    right = round(sum(line.how_many * line.price for line in node_input.lines) + node_input.shipping, 2)
    return "" if right == node_input.total else f"The total is {node_input.total:.2f}, but it should be {right:.2f}."


def paid_check(node_input: Invoice) -> str:
    return f"We have already paid invoice {node_input.number}." if node_input.number in PAID else ""


def supplier_check(node_input: Invoice) -> str:
    account = SUPPLIERS.get(node_input.supplier.strip(" ."))        # "Stitch and Co." is the same company
    if not account:
        return f"We don't know {node_input.supplier}."
    return "" if account == node_input.account_ending else f"The account of {node_input.supplier} ends in {account}, not in {node_input.account_ending}."


together = JoinNode(name="together")


def decide(node_input: dict, invoice: Invoice):
    """The rules of the theatre. No model, no feeling, always the same."""
    if node_input["sum_check"] or node_input["paid_check"]:
        return Event(route="back", output=node_input["sum_check"] or node_input["paid_check"])
    if node_input["supplier_check"]:
        return Event(route="ask", output=node_input["supplier_check"])
    if invoice.total > LIMIT:
        return Event(route="ask", output=f"{invoice.total:.2f} euros is more than {LIMIT}.")
    return Event(route="pay", output="Everything is fine.")


def ask(node_input: str, invoice: Invoice):
    yield RequestInput(message=f"Grace, may I pay {invoice.total:.2f} euros to {invoice.supplier}? {node_input}",
                       payload=invoice, response_schema=Answer)


def answer(node_input: Answer):
    return Event(route=node_input.yes, output=node_input.why or ("Grace says yes." if node_input.yes else "Grace says no."))


@node(retry_config=RetryConfig(max_attempts=4, initial_delay=0.5, exceptions=[ConnectionError]), timeout=10)
async def pay(invoice: Invoice) -> str:
    return await transfer(invoice.number, invoice.total)


letter = Agent(
    name="letter", model=SMALL,
    instruction="You work in the office of the Moon Theatre. You get the reason why we don't pay the invoice {invoice}. "
                "Write a short, friendly answer to the supplier: two sentences, with the number of the invoice and the reason. All prices are in euros. Sign with Moon Theatre.")


def send(node_input: str):
    """Here, a real program would send an email."""
    return Event(message="The letter is on its way.")


def tell(node_input: str):
    return Event(message=node_input)
