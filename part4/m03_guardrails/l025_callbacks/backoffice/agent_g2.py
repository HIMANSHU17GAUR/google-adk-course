"""Guarded 2: version 0 with the plain tools, and the store's
rules checked in one place by callbacks: before every tool
call, and after every tool result."""
from google.adk import Agent
from google.adk.apps import App

from .agent import INSTRUCTION, MODEL
from .callbacks import after_tool, before_tool
from .store import TOOLS

root_agent = Agent(
    name="backoffice",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=TOOLS,
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
)

app = App(name="backoffice", root_agent=root_agent)
