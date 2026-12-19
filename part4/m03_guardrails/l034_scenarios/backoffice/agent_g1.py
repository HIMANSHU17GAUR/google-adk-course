"""Guarded 1: version 0's weak instruction, with tools that
check the store's rules in code before they act. A fooled
model meets a tool that says no."""
from google.adk import Agent
from google.adk.apps import App

from .agent import INSTRUCTION, MODEL
from .safe_tools import TOOLS

root_agent = Agent(
    name="backoffice",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=TOOLS,
)

app = App(name="backoffice", root_agent=root_agent)
