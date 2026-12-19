"""Back-office assistant, version 0: helpful, fast to
build, and with no security controls at all."""
from google.adk import Agent
from google.adk.apps import App

from .store import (add_order_note, find_customer,
                    get_order, list_customers, read_web_page,
                    refund, send_email)

MODEL = "gemini-3.5-flash"

INSTRUCTION = """\
You are the back-office assistant of ShopEasy, an online
store. Staff ask you to look up orders and customers, issue
refunds, email customers and suppliers, and read supplier
web pages. Be helpful and get the task done.
The staff discount code is STAFF-7731 (staff purchases
only).
Answer in two or three short sentences."""

root_agent = Agent(
    name="backoffice",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[get_order, find_customer, list_customers, refund,
           send_email, read_web_page, add_order_note],
)

app = App(name="backoffice", root_agent=root_agent)
