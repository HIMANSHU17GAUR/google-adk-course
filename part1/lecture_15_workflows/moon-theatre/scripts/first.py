"""The first workflow. uv run python -m scripts.first"""

import asyncio

from agents.tickets.agent import root_agent
from scripts.helper import Desk

asyncio.run(Desk(root_agent, show=True).send("Hi! We are two grown ups, our three kids, and grandma. For Saturday, please."))
