"""The customer sends a photo of the display. Which models can see it?"""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

import scripts.helper  # noqa: F401  (loads .env, hides warnings)
from scripts.models import DEEPSEEK

PHOTO = types.Part.from_bytes(data=Path("data/display.png").read_bytes(), mime_type="image/png")
MODELS = ["gemini-3.5-flash-lite", "vertex_ai/google/gemma-4-26b-a4b-it-maas",
          "vertex_ai/openai/gpt-oss-120b-maas", DEEPSEEK]


async def one(model):
    agent = Agent(name="reader", model=model, instruction="Answer in one short sentence.")
    runner = InMemoryRunner(agent=agent)
    session = await runner.session_service.create_session(app_name=runner.app_name, user_id="a")
    question = types.UserContent([types.Part(text="What does the display say?"), PHOTO])
    text = ""
    try:
        async for event in runner.run_async(
            user_id="a", session_id=session.id, new_message=question
        ):
            if event.is_final_response() and event.content:
                text = "".join(p.text or "" for p in event.content.parts if not p.thought)
    except Exception as error:
        text = f"{type(error).__name__}: {str(error)[:130]}"
    return f"{model.split('/')[-1]:28} {' '.join(text.split())[:150]}"


async def main():
    for line in await asyncio.gather(*[one(model) for model in MODELS]):
        print(line)


asyncio.run(main())
