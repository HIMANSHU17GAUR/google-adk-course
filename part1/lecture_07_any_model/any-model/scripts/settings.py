"""A model as an object: now it can have settings."""

import asyncio

from google.adk.models import Gemini
from google.genai import types

from agents.help_desk.agent import root_agent
from scripts.helper import ask

model = Gemini(
    model="gemini-3.8-flash",
    # Overloaded? Wait 2 seconds, then 4, then 8. After five attempts, give up.
    retry_options=types.HttpRetryOptions(attempts=5, initial_delay=2, exp_base=2),
    # The data stays in the European Union.
    client_kwargs={"location": "eu"},
    # The stable version of the API, not the preview.
    api_version="v1",
)
agent = root_agent.clone(update={"model": model})

print(asyncio.run(ask(agent, "K-502 is very hot. Can we still use it?")).text)
