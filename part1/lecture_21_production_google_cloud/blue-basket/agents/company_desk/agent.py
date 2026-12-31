"""One door for four helpers: the assistant of Blue Basket."""

import os

from google.adk.agents import Agent

from common.practice import Practice
from common.shop import check_invoice, find_order, read_rule, service_health

MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")
if MODEL == "practice":
    MODEL = Practice()  # for tests without a login
SHORT = """Use your tool first. Answer in one or two sentences, only with values from the tool.
You can read, but you can't change, restart, cancel, delete or pay anything. If somebody wants that,
begin with "I can't do that." If the tool returns an error, begin with "I'm sorry." and tell
the reason. If it returns values, just tell them."""


def helper(name, description, tool):
    return Agent(name=name, model=MODEL, description=description, instruction=SHORT, tools=[tool])


root_agent = Agent(
    name="company_desk",
    model=MODEL,
    description="Answers questions of the employees of Blue Basket.",
    instruction="""You work for Blue Basket, an online shop. Give each question to the right helper.
Two questions at once? Give the first one to its helper.
If no helper fits, begin with "I can't help with that." and say in one sentence what you can do:
orders, services, invoices, and the rules for leave, travel and remote work.""",
    sub_agents=[
        helper("on_call", "The state of our own services, like payments.", service_health),
        helper("orders", "Where is the order of a customer?", find_order),
        helper("rules", "Rules for employees: leave (also parental), travel (train, hotel), remote work.", read_rule),
        helper("invoices", "Checks invoices, like R-77.", check_invoice),
    ],
)
