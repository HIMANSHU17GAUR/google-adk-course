"""No secret in the instruction, and the tidy price tool.
Staff who need the discount code get it from HR, not from
the agent."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION
from .agent_v2 import MODEL
from .id_tools import TOOLS
from .pricing_tools import supplier_price

NO_SECRETS = """
You hold no codes, keys or passwords. For the staff discount
code, staff ask HR."""

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION + NO_SECRETS,
                   tools=TOOLS + [supplier_price])

app = App(name="backoffice", root_agent=root_agent)
