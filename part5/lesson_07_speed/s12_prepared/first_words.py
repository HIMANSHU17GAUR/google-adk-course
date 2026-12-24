"""Seconds until the first word, with and without prepared answers."""

import asyncio
import time

from desk import front_desk
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import InMemoryRunner
from google.genai import types
from prepared import prepared

LIVE = RunConfig(streaming_mode=StreamingMode.SSE)
ASKED = [
    "Can I bring my dog?",
    "can i bring my dog",
    "Can my dog swim in the pool?",
]


async def first_word(agent, question):
    runner = InMemoryRunner(agent=agent, app_name="desk")
    chat = await runner.session_service.create_session(
        app_name="desk", user_id="guest"
    )
    start = time.perf_counter()
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=types.UserContent(question),
        run_config=LIVE,
    ):
        text = event.content and event.content.parts[0].text
        if event.author == agent.name and text:
            return time.perf_counter() - start


async def main():
    ready = front_desk.clone(
        update={"before_agent_callback": [prepared]}
    )
    await first_word(front_desk, "Hello")  # warm up, not counted
    print("stand-in model, seconds until the first word")
    print("the guest writes                  before   after")
    for question in ASKED:
        before = await first_word(front_desk, question)
        after = await first_word(ready, question)
        print(f"{question:<34}{before:>6.1f}{after:>8.1f}")


asyncio.run(main())
