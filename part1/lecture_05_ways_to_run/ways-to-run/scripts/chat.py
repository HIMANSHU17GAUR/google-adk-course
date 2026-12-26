"""A small chat. The conversation is saved in a file, for each person."""

import asyncio
import sys

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()
APP = "parcel_agent"


async def main(user: str):
    sessions = DatabaseSessionService("sqlite+aiosqlite:///chat.db")
    runner = Runner(
        app_name=APP,
        agent=root_agent,
        session_service=sessions,
        auto_create_session=True,
    )
    while (text := input(f"{user}: ")) != "exit":
        message = types.Content(role="user", parts=[types.Part(text=text)])
        async for event in runner.run_async(
            user_id=user, session_id=f"chat-{user}", new_message=message
        ):
            if event.is_final_response():
                print("agent:", event.content.parts[-1].text)
    await runner.close()


asyncio.run(main(sys.argv[1]))
