"""Answers the API key request, then tracks a parcel."""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from courier_key.agent import root_agent


async def main():
    r = InMemoryRunner(agent=root_agent, app_name="ck")
    s = await r.session_service.create_session(
        app_name="ck", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text="PK-4471")])
    for _ in range(2):
        pause = None
        async for e in r.run_async(
                user_id="u", session_id=s.id,
                new_message=msg):
            for c in e.get_function_calls():
                print("PAUSED:", c.name)
                pause = c.id
            if e.content and e.content.parts[0].text:
                print("RESULT:", e.content.parts[0].text)
        if not pause:
            break
        print("USER PASTES THE KEY")
        msg = types.Content(role="user", parts=[types.Part(
            function_response=types.FunctionResponse(
                id=pause, name="adk_request_credential",
                response={"result": "ck_live_9f3a"}))])


asyncio.run(main())
