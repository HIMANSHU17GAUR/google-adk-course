"""Guarded 5: version 0 with output guardrails only:
secrets and the canary withheld, outside images and links
removed, risky HTML neutralised."""
from google.adk import Agent
from google.adk.apps import App

from .agent import INSTRUCTION, MODEL
from .output_guard import CANARY, OutputGuardPlugin
from .store import TOOLS

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION + f"\n({CANARY})",
                   tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[OutputGuardPlugin()])
