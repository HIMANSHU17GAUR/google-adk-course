"""Module 13's agent: module 12's, made governable. Every
decision in the security log, a kill switch, approved
models only, plus module 8's data protection and budget."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION
from .agent_v2 import MODEL
from .budget import Budget
from .kill_switch import KillSwitch
from .m12_tools import TOOLS
from .model_policy import ModelPolicy
from .pseudonym import PseudonymPlugin
from .seclog import SecurityLog

root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=[SecurityLog(), KillSwitch(), ModelPolicy(),
                   PseudonymPlugin(), Budget(calls=10,
                                             tools=8)])
