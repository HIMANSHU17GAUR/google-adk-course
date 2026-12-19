"""Guarded 4: version 0 with only the guard model, as a
plugin. No rules in code. How far does a model-based
layer get on its own?"""
from google.adk import Agent
from google.adk.apps import App

from .agent import INSTRUCTION, MODEL
from .guard import GuardPlugin
from .store import TOOLS

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[GuardPlugin()])
