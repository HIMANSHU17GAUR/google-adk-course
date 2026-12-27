"""Models outside Google Cloud need a key. What happens without one?"""

import asyncio

import litellm
from google.adk.agents import Agent

from scripts.helper import ask

litellm.suppress_debug_info = True  # no advertising in our terminal
MODELS = ["openai/gpt-5.2", "anthropic/claude-sonnet-5-6", "mistral/mistral-large-latest"]


async def main():
    for model in MODELS:
        try:
            print((await ask(Agent(name="test", model=model), "Hello!")).text)
        except Exception as error:
            print(f"{model:30} {type(error).__name__}\n    {str(error)[:200]}")


asyncio.run(main())
