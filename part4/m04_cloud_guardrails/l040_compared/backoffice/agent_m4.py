"""Module 4's agent: Module 3's own layers plus Model Armor.
Model Armor runs first, so our other plugins (which rewrite
outside text and replies) cannot skip it."""
from google.adk.apps import App
from google.adk.plugins.global_instruction_plugin import (
    GlobalInstructionPlugin)

from .agent_g3 import GLOBAL
from .agent_m3 import root_agent
from .armor_plugin import ArmorPlugin
from .guard import GuardPlugin
from .output_guard import OutputGuardPlugin
from .plugin import StoreRulesPlugin
from .receipts import ReceiptPlugin

app = App(name="backoffice", root_agent=root_agent, plugins=[
    ArmorPlugin(),         # managed screening, three places
    GuardPlugin(),         # our business-aware guard model
    StoreRulesPlugin(),    # limits and taint, in code
    OutputGuardPlugin(),   # secrets, images, links
    ReceiptPlugin(),       # what really happened
    GlobalInstructionPlugin(GLOBAL)])
