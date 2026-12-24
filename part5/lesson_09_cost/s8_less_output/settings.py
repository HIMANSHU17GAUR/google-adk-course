"""Two settings for the output, and what the model gets.

python settings.py
"""

import asyncio
import logging

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

logging.getLogger("google_adk").setLevel("ERROR")


class Robot(BaseLlm):
    """A stand-in model. It shows the settings it was given."""

    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        got = request.config
        level = got.thinking_config.thinking_level.value
        print("max_output_tokens:", got.max_output_tokens)
        print("thinking_level:   ", level)
        part = types.Part(text="ok")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


desk = Agent(
    name="front_desk",
    model=Robot(),
    generate_content_config=types.GenerateContentConfig(
        max_output_tokens=2_000,  # answer AND thinking
        thinking_config=types.ThinkingConfig(
            thinking_level="low"
        ),
    ),
)

if __name__ == "__main__":
    print("What the stand-in model gets from ADK")
    runner = InMemoryRunner(agent=desk)
    asyncio.run(runner.run_debug("Hi", quiet=True))
    levels = [level.value for level in types.ThinkingLevel]
    print("levels in the library:", ", ".join(levels[1:]))
