"""Module 4: the version-0 agent (no guardrails of its own)
with ADK's built-in Model Armor plugin. It screens three
places: the user's text before each model call, every tool
result, and every reply."""
from google.adk.apps import App
from google.adk.integrations.model_armor import (
    ModelArmorConfig, ModelArmorPlugin)

from . import armor
from .agent import root_agent

config = ModelArmorConfig(
    prompt_template_name=armor.template("prompt"),
    tool_output_template_name=armor.template("tool"),
    response_template_name=armor.template("response"),
)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[ModelArmorPlugin(config=config)])
