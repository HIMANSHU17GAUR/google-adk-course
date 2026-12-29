"""The finished plan. It survives a hello, a broken bank, and a wrong answer."""

import asyncio

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import RetryConfig, node

from .bank import transfer
from .steps import DEFAULT_ROUTE, SMALL, Invoice, answer, ask, decide, letter, paid_check, send, sum_check, supplier_check, tell, together

TRIES = 4

read = Agent(                                                           # no output_key any more
    name="read", model=SMALL, output_schema=Invoice,
    instruction="Read this invoice. Write down only what is there. Don't calculate, and don't correct anything. "
                "Is it not an invoice? Then leave the number empty.")


def first_look(node_input: Invoice, invoice: Invoice | None = None):
    """Only a real invoice goes into the state. And only one for each conversation."""
    if not node_input.number or not node_input.lines:
        return Event(route="nothing", output="This is not an invoice. I haven't changed anything.")
    if invoice and invoice != node_input:
        return Event(route="nothing", output=f"Here, we talk about {invoice.number}. Please start a new conversation for {node_input.number}.")
    return Event(route="invoice", output=node_input, state={"invoice": node_input.model_dump()})


@node(retry_config=RetryConfig(max_attempts=TRIES, initial_delay=0.5, exceptions=[ConnectionError, TimeoutError]))
async def pay(ctx: Context, invoice: Invoice):
    """Four tries. And if the bank is really closed, we don't fall over."""
    try:
        async with asyncio.timeout(10):                                 # the time limit is inside, so we can catch it
            receipt = await transfer(invoice.number, invoice.total)
        return Event(route="paid", output=receipt)
    except (ConnectionError, TimeoutError):
        if ctx.attempt_count < TRIES:
            raise                                                       # ADK waits, and tries again
        return Event(route="later", output="The bank doesn't answer. Grace, please try again this evening.")


def tell_grace(node_input: str):
    """Here, a real program would write a ticket."""
    return Event(message=node_input)


def build(read, letter) -> Workflow:
    """The two steps with a model come from outside. So a test can put in something else."""
    return Workflow(
        name="one_invoice",
        description="Checks one invoice, and pays it, asks a person, or writes back.",
        edges=[
            ("START", read, first_look),
            (first_look, {"invoice": (sum_check, paid_check, supplier_check), "nothing": tell}),
            ((sum_check, paid_check, supplier_check), together, decide),
            (decide, {"pay": pay, "back": letter, DEFAULT_ROUTE: ask}),
            (ask, answer),
            (answer, {True: pay, False: letter}),
            (pay, {"paid": tell, "later": tell_grace}),
            (letter, send),
        ],
    )


one_invoice = build(read, letter)
