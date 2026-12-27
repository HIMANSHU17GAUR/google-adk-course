"""How long does the customer look at an empty screen?"""

import asyncio
import time

from google.adk.agents import Agent, RunConfig
from google.adk.agents.run_config import StreamingMode
from google.adk.runners import InMemoryRunner
from google.genai import types

import scripts.helper  # noqa: F401  (loads .env, hides warnings)

MODELS = [("gemini-3.5-flash-lite", None), ("gemini-3.8-flash", None), ("gemini-3.8-flash", "LOW"),
          ("gemini-4-neon", None), ("gemini-4-neon", "LOW"),
          ("vertex_ai/google/gemma-4-26b-a4b-it-maas", None),
          ("vertex_ai/openai/gpt-oss-120b-maas", None)]
QUESTION = types.UserContent("Explain in 150 words how to clean a coffee machine.")


async def one(model, level):
    config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level=level)) if level else None
    agent = Agent(name="writer", model=model, generate_content_config=config)
    runner = InMemoryRunner(agent=agent)
    session = await runner.session_service.create_session(app_name=runner.app_name, user_id="a")
    start, first = time.time(), None
    async for event in runner.run_async(
        user_id="a", session_id=session.id, new_message=QUESTION,
        run_config=RunConfig(streaming_mode=StreamingMode.SSE),
    ):
        parts = event.content.parts if event.content else []
        if first is None and any(p.text and not p.thought for p in parts or []):
            first = time.time() - start
    print(f"{model.split('/')[-1]:26} {level or 'normal':7} first word {first:5.1f} s   finished {time.time() - start:5.1f} s", flush=True)


async def main():
    for model, level in MODELS:  # one after the other, so they do not disturb each other
        await one(model, level)


asyncio.run(main())
