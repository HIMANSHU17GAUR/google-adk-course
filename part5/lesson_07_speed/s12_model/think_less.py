"""Less thinking for easy work. Does the setting arrive?

python think_less.py
"""

import asyncio
import logging

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

logging.getLogger("google_adk").setLevel(logging.ERROR)


class Robot(BaseLlm):
    """A robot plays the model. It says what it was given."""

    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        thinking = request.config.thinking_config
        level = thinking and thinking.thinking_level.value
        said = f"thinking level: {level or 'the default'}"
        part = types.Part(text=said)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


MODEL = LITE = Robot()  # with Gemini: two model names


as_it_is = Agent(name="as_it_is", model=MODEL)


def thinks(level):
    return types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level=level
        )
    )


front_desk = Agent(
    name="front_desk",
    model=MODEL,
    generate_content_config=thinks("low"),
)
reader = Agent(
    name="reader",
    model=LITE,
    generate_content_config=thinks("minimal"),
)


async def main():
    print("stand-in model")
    for agent in (as_it_is, front_desk, reader):
        runner = InMemoryRunner(agent=agent)
        events = await runner.run_debug("Hi", quiet=True)
        said = events[-1].content.parts[0].text
        print(f"{agent.name:<12}{said}")


if __name__ == "__main__":
    asyncio.run(main())
