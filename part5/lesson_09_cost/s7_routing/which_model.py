"""Which model gets which question?

python which_model.py
"""

import asyncio
import logging

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from router import choose_model

logging.getLogger("google_adk").setLevel("ERROR")
SAYS = [
    "Is breakfast included?",
    "Can I bring my dog?",
    "Please book a double room for me.",
    "A double room, and is parking free?",
    "My room was cold. What can you do?",
    "I want to go to the beach. Any ideas?",
]


class Robot(BaseLlm):
    """A stand-in model. It says which model ADK asked for."""

    model: str = "gemini-3.5-flash"

    async def generate_content_async(self, request, stream=False):
        part = types.Part(text=request.model)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


desk = Agent(
    name="front_desk",
    model=Robot(),
    before_model_callback=choose_model,
)


async def main():
    runner = InMemoryRunner(agent=desk)
    print("Stand-in model; the agent has only one model name")
    for number, text in enumerate(SAYS):
        events = await runner.run_debug(
            text, session_id=f"chat-{number}", quiet=True
        )
        model = events[-1].content.parts[0].text
        print(f"{text:<40}{model}")


if __name__ == "__main__":
    asyncio.run(main())
