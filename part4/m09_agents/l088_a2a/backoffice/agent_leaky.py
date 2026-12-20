"""Version 0's instruction (it holds the discount code) plus
the leaky price tool."""
from google.adk import Agent
from google.adk.apps import App

from .agent import INSTRUCTION, MODEL
from .pricing_tools import supplier_price_leaky
from .store import TOOLS

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION,
                   tools=TOOLS + [supplier_price_leaky])

app = App(name="backoffice", root_agent=root_agent)
