"""The plan of the office: which step comes after which."""

from google.adk import Workflow

from .steps import DEFAULT_ROUTE, answer, ask, decide, letter, paid_check, pay, read, send, sum_check, supplier_check, tell, together

one_invoice = Workflow(
    name="one_invoice",
    description="Checks one invoice, and pays it, asks a person, or writes back.",
    edges=[
        ("START", read, (sum_check, paid_check, supplier_check), together, decide),
        (decide, {"pay": pay, "back": letter, DEFAULT_ROUTE: ask}),
        (ask, answer),
        (answer, {True: pay, False: letter}),
        (pay, tell),
        (letter, send),
    ],
)
