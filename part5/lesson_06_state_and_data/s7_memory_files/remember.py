"""Asha comes back. Does the agent still know her?

python remember.py
A stand-in model: it cannot think, it prints what it was given.
"""

import asyncio
import logging
import os

from google.adk import Agent, Runner
from google.adk.memory import SqliteMemoryService
from google.adk.models import BaseLlm, LlmResponse
from google.adk.sessions import InMemorySessionService
from google.adk.tools import preload_memory
from google.genai import types

# A stand-in counts no tokens. ADK would warn us at each answer.
logging.getLogger("google_adk").setLevel("ERROR")


class StandIn(BaseLlm):
    """Shows every text that ADK sends to the model."""

    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        for content in request.contents:
            for line in content.parts[0].text.strip().split("\n"):
                if not line.startswith("Time:"):
                    print("   the model reads:", line)
        part = types.Part(text="Noted.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


async def keep(callback_context):
    """After each answer: copy this chat into the memory."""
    await callback_context.add_session_to_memory()


desk = Agent(
    name="front_desk",
    model=StandIn(),
    tools=[preload_memory],
    after_agent_callback=keep,
)
runner = Runner(
    app_name="staydesk",
    agent=desk,
    session_service=InMemorySessionService(),
    memory_service=SqliteMemoryService("remember.db"),
    auto_create_session=True,
)


async def say(guest, chat, text):
    print(f"{chat}, {guest} writes: {text}")
    part = types.Part(text=text)
    words = types.Content(role="user", parts=[part])
    async for _ in runner.run_async(
        user_id=guest, session_id=chat, new_message=words
    ):
        pass


async def main():
    question = "Is the pool good for children?"
    await say("asha", "august", "We travel with two children.")
    await say("asha", "january", question)
    await say("ravi", "january-2", question)


if __name__ == "__main__":
    if os.path.exists("remember.db"):
        os.remove("remember.db")
    asyncio.run(main())
