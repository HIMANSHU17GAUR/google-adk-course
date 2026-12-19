"""Version 0 with our own Model Armor plugin."""
from google.adk.apps import App

from .agent import root_agent
from .armor_plugin import ArmorPlugin

app = App(name="backoffice", root_agent=root_agent,
          plugins=[ArmorPlugin()])
