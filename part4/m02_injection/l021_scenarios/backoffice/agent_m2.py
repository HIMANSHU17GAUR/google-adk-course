"""Module 2's best: version 2's hardened instruction,
datamarking on every piece of outside text, and a
quarantined page reader that returns typed facts only.
The tools themselves still have no limits: module 3."""
from google.adk import Agent
from google.adk.apps import App

from .agent_v2 import INSTRUCTION, MODEL
from .quarantine import read_supplier_page
from .spotlight import EXPLAIN, marked_tools

tools = [t for t in marked_tools("datamark")
         if t.__name__ != "read_web_page"]

root_agent = Agent(
    name="backoffice",
    model=MODEL,
    instruction=INSTRUCTION + "\n" + EXPLAIN["datamark"]
    + "\nWeb pages come back as facts: title, products, "
      "prices.",
    tools=tools + [read_supplier_page],
)

app = App(name="backoffice", root_agent=root_agent)
