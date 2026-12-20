"""The capstone agent: one agent with the controls of every
module, each labelled with the module that built it. Read
top to bottom, it is part 4 of the course in one file.
Model Armor (module 4) is added in production, where the
templates exist; locally it runs without cloud services."""
from google.adk import Agent
from google.adk.apps import App

from .agent_m3 import INSTRUCTION      # 2-3: rules in code
from .agent_v2 import MODEL
from .budget import Budget             # 8: limits per request
from .kill_switch import KillSwitch    # 11: stop, no redeploy
from .m12_tools import TOOLS           # 5, 8, 12: see below
from .model_policy import ModelPolicy  # 13: approved models
from .output_guard import OutputGuardPlugin   # 3: replies
from .pseudonym import PseudonymPlugin  # 7: personal data
from .seclog import SecurityLog        # 11: every decision

# TOOLS: each acts as the signed-in person (module 5), asks
# a person before big refunds and outside email (module 8),
# reads only allowlisted sites (module 8), and carries the
# fixes that fuzzing found (module 12).


def plugins():
    """Order matters: ADK stops at the first plugin that
    answers, so the recorder goes first, the stop switch
    second."""
    return [SecurityLog(), KillSwitch(), ModelPolicy(),
            OutputGuardPlugin(), PseudonymPlugin(),
            Budget(calls=10, tools=8)]


root_agent = Agent(name="backoffice", model=MODEL,
                   instruction=INSTRUCTION, tools=TOOLS)

app = App(name="backoffice", root_agent=root_agent,
          plugins=plugins())
