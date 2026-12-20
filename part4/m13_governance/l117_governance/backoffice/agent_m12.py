"""Module 12's agent: module 8's, with the two fixes that
testing found (backoffice/m12_tools.py)."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION
from .agent_v2 import MODEL
from .budget import Budget
from .m12_tools import TOOLS
from .pseudonym import PseudonymPlugin

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[PseudonymPlugin(), Budget(calls=10,
                                             tools=8)])
