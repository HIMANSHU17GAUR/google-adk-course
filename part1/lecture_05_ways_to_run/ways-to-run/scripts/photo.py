"""Text and a picture in one message."""

import asyncio
from pathlib import Path

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()


async def main():
    runner = InMemoryRunner(agent=root_agent)
    runner.auto_create_session = True
    picture = Path("data/label.png").read_bytes()
    message = types.Content(
        role="user",
        parts=[
            types.Part(text="This label is from my parcel. Where is it now?"),
            types.Part.from_bytes(data=picture, mime_type="image/png"),
        ],
    )
    async for event in runner.run_async(
        user_id="anna", session_id="s1", new_message=message
    ):
        for part in event.content.parts:
            print(part.function_call or part.function_response or part.text)


asyncio.run(main())
