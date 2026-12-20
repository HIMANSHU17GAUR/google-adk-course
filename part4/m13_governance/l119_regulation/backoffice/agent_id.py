"""Module 5's agent: Module 3's instruction, with tools that
check who the authenticated user is, for reads as well as
writes."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION
from .agent_v2 import MODEL
from .id_tools import TOOLS

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent)
