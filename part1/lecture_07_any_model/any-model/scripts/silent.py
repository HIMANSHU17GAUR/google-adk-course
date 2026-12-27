"""The key for the first model is missing. Who notices?"""

import asyncio

import litellm
from google.adk.models import FallbackModel

from agents.help_desk.agent import root_agent
from scripts.helper import ask

litellm.suppress_debug_info = True  # no advertising in our terminal

model = FallbackModel(models=["openai/gpt-5.2", "gemini-3.8-flash"])
agent = root_agent.clone(update={"model": model})


async def main():
    result = await ask(agent, "K-104 shows E07. What can I do?")
    print("answer:  ", result.text[:120])
    print("we want: ", model.model)
    print("we get:  ", result.model)


asyncio.run(main())
