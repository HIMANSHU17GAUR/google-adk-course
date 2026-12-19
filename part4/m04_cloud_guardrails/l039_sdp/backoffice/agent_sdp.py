"""Version 0 with Model Armor's advanced SDP template.
deidentify_sensitive_data=True: when personal data is the
only problem, the plugin passes the text on with the data
replaced, instead of blocking the whole message."""
from google.adk.apps import App
from google.adk.integrations.model_armor import (
    ModelArmorConfig, ModelArmorPlugin)

from . import armor
from .agent import root_agent

config = ModelArmorConfig(
    prompt_template_name=armor.template("sdp"),
    response_template_name=armor.template("sdp"),
    deidentify_sensitive_data=True,
)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[ModelArmorPlugin(config=config)])
