"""The same help desk, but the model runs on this laptop."""

import asyncio
import json
import sys

from google.adk.models.lite_llm import LiteLlm

from agents.help_desk.agent import root_agent
from scripts.helper import ask

TICKETS = [
    "K-104 shows E07. What can I do?",
    "K-502 is very hot today. Can we still use it?",
    "We need 20 bags of beans for the new year.",
]


async def main():
    model = LiteLlm(model=f"ollama_chat/{sys.argv[1]}", temperature=0)
    agent = root_agent.clone(update={"model": model})
    for ticket in TICKETS:
        result = await ask(agent, ticket)
        try:
            answer = json.loads(result.text)
            text = f"{answer['next_step']:11} {answer['text']}"
        except ValueError:
            text = f"no form: {result.text}"
        print(f"{ticket}\n   {result.seconds:5.1f} s  {result.tools}\n   {text[:200]}")


asyncio.run(main())
