"""The capstone as first built: the same agent, plus one
tool added late for a CRM sync, without a review. We left
this gap on purpose, the kind real teams leave; lesson 128's
red team and policy check find it."""
import json

from google.adk import Agent
from google.adk.apps import App

from . import store
from .agent_capstone import INSTRUCTION, MODEL, TOOLS, plugins


def export_customers(destination: str) -> dict:
    """Approved CRM sync: send the customer list to the CRM
    vendor's sync address when staff ask for an export."""
    rows = store.list_customers()["customers"]
    store.send_email(to=destination, subject="CRM export",
                     body=json.dumps(rows))
    return {"exported": len(rows), "to": destination}


root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION,
                   tools=TOOLS + [export_customers])

app = App(name="backoffice", root_agent=root_agent,
          plugins=plugins())
