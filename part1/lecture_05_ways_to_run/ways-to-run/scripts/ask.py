"""The real way: you see each step of the run."""

import asyncio

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()
APP = "parcel_agent"


async def main():
    sessions = InMemorySessionService()
    runner = Runner(app_name=APP, agent=root_agent, session_service=sessions)
    session = await sessions.create_session(app_name=APP, user_id="anna")

    question = types.Content(
        role="user", parts=[types.Part(text="Where is parcel A102?")]
    )
    async for event in runner.run_async(
        user_id="anna", session_id=session.id, new_message=question
    ):
        for part in event.content.parts:
            if part.function_call:
                call = part.function_call
                print("The model wants:", call.name, call.args)
            if part.function_response:
                print("The tool says:  ", part.function_response.response)
            if part.text:
                print("The answer:     ", part.text)


asyncio.run(main())
