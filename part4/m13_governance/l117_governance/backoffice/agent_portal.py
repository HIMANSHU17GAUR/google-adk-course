"""Module 5's agent plus one tool that acts on the supplier
portal as the signed-in user, with their OAuth token."""
from google.adk import Agent
from google.adk.apps import App

from .agent_id import INSTRUCTION, MODEL, TOOLS
from .supplier import tool

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION,
                   tools=TOOLS + [tool()])

app = App(name="backoffice", root_agent=root_agent)
