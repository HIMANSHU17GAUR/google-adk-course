"""Module 8's agent: module 7's data protection, plus safe
actions and a budget for every request."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION
from .agent_v2 import MODEL
from .budget import Budget
from .m8_tools import TOOLS
from .pseudonym import PseudonymPlugin

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[PseudonymPlugin(), Budget(calls=10,
                                             tools=8)])
