"""A spy instead of Gemini: it prints what the model would read."""
import asyncio
import textwrap

from desk import person_says, talk
from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types


class Spy(BaseLlm):
    model: str = "spy"

    async def generate_content_async(self, request, stream=False):
        if len(request.contents) > 1:
            for content in request.contents:
                for part in content.parts:
                    print(textwrap.fill(
                        f"{content.role:<7}{part.text}", 84,
                        subsequent_indent=" " * 7))
        yield LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text="I called Meera.")]))


async def meera(service, chat, note):
    await person_says(service, chat, "meera", "It takes 3 to 5 days.")


asyncio.run(talk(Agent(name="front_desk", model=Spy()), [
    "You took the money twice!", meera, "When will I have it?"]))
