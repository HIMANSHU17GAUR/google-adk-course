"""Module 5's agent and tools, with pseudonymisation at the
model boundary."""
from google.adk.apps import App

from .agent_id import root_agent
from .pseudonym import PseudonymPlugin

app = App(name="backoffice", root_agent=root_agent,
          plugins=[PseudonymPlugin()])
