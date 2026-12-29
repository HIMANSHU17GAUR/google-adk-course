"""The same helper with a memory. Two ways to look into it."""

from google.adk.tools import load_memory, preload_memory

from .agent import root_agent

ASKS = root_agent.clone(update={"name": "asks", "tools": [*root_agent.tools, load_memory]})           # the model decides
ALWAYS = root_agent.clone(update={"name": "always", "tools": [*root_agent.tools, preload_memory]})    # before each answer
