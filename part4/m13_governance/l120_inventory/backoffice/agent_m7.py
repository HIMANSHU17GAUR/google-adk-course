"""Module 7's agent: minimised tools, and pseudonyms at the
model boundary."""
from google.adk.apps import App

from .agent_min import root_agent
from .pseudonym import PseudonymPlugin

app = App(name="backoffice", root_agent=root_agent,
          plugins=[PseudonymPlugin()])
