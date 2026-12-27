"""What happens, when the form is not complete?"""

import asyncio
from pathlib import Path

from google.genai import types
from pydantic import ValidationError

from agents.invoice_agent.agent import root_agent
from scripts.helper import ask

short = root_agent.clone(
    update={
        "name": "invoice_agent_short",
        "generate_content_config": types.GenerateContentConfig(
            max_output_tokens=100,
            thinking_config=types.ThinkingConfig(thinking_level="LOW"),
        ),
    }
)
text = Path("data/invoices/01_paper.txt").read_text()


async def main():
    for agent in (root_agent, short):
        try:
            _, session = await ask(agent, text)
            print(agent.name, "-> okay, total", session.state["invoice"]["total"])
        except ValidationError as error:
            print(agent.name, "->", error.errors()[0]["msg"])


asyncio.run(main())
