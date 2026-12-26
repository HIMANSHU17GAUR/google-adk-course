"""The answer appears piece by piece, like in a chat app."""

import asyncio
import sys
import time

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import InMemoryRunner
from google.genai import types

load_dotenv()
writer = Agent(
    name="writer",
    model="gemini-3.8-flash",
    instruction="You write friendly emails for a small online shop.",
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low")
    ),
)
TASK = "Parcel A102 is lost. Write an email to the customer, with 250 words."


async def main(mode: StreamingMode):
    runner = InMemoryRunner(agent=writer)
    runner.auto_create_session = True
    message = types.Content(role="user", parts=[types.Part(text=TASK)])
    start, pieces, first = time.time(), 0, 0
    async for event in runner.run_async(
        user_id="anna",
        session_id="s1",
        new_message=message,
        run_config=RunConfig(streaming_mode=mode),
    ):
        if event.partial or mode == StreamingMode.NONE:
            first = first or time.time() - start
            pieces += 1
            print(event.content.parts[0].text, end="", flush=True)
    print(f"\n\n{pieces} pieces. First text after {first:.1f} seconds,", end=" ")
    print(f"ready after {time.time() - start:.1f} seconds.")


asyncio.run(main(StreamingMode.SSE if "sse" in sys.argv else StreamingMode.NONE))
