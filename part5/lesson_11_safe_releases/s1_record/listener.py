"""A stand-in model. It keeps what ADK would send to Gemini."""

import asyncio
import logging
import os

# A wall. If we forget a robot, the call ends on this laptop.
os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ["GOOGLE_GEMINI_BASE_URL"] = "http://127.0.0.1:9"
logging.getLogger("google_adk").setLevel("ERROR")

from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402
from google.genai import types  # noqa: E402


class Listener(BaseLlm):
    model: str = "stand-in model"
    heard: list = []

    async def generate_content_async(self, request, stream=False):
        self.heard.append(request.model_copy(deep=True))
        hello = types.Part(text="Hello")
        yield LlmResponse(
            content=types.Content(role="model", parts=[hello])
        )


def what_the_model_gets(agent):
    """The full prompt, and the form of every tool."""
    ear = Listener(heard=[])
    copy = agent.clone(update={"model": ear})
    runner = InMemoryRunner(agent=copy)
    asyncio.run(runner.run_debug("Hello", quiet=True))
    sent = ear.heard[0].config
    forms = [
        form.model_dump(exclude_none=True)
        for tool in sent.tools or []
        for form in tool.function_declarations
    ]
    return sent.system_instruction, forms
