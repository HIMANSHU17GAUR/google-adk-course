"""The name of the model comes from outside. The code stays the same everywhere."""

import asyncio
import json
import os

from agents.help_desk.agent import root_agent
from scripts.helper import ask

MODEL = os.getenv("HELP_DESK_MODEL", "gemini-3.8-flash")

agent = root_agent.clone(update={"model": MODEL})
result = asyncio.run(ask(agent, "K-104 shows E07. What can I do?"))

print("model: ", result.model)
print("answer:", json.loads(result.text)["text"])
