"""Module 5's agent with Cedar making every access decision."""
from google.adk import Agent
from google.adk.apps import App

from .agent_id import INSTRUCTION, MODEL
from .cedar_tools import TOOLS

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent)
