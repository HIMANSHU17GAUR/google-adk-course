"""Answers a confirmation pause with yes or no."""
import asyncio
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

from refund_confirm.agent import root_agent


async def run(text, confirmed):
    r = InMemoryRunner(agent=root_agent, app_name="rf")
    s = await r.session_service.create_session(
        app_name="rf", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    pause = None
    for turn in range(2):
        async for e in r.run_async(
                user_id="u", session_id=s.id,
                new_message=msg):
            for c in e.get_function_calls():
                print("  PAUSED:", c.args.get("message"))
                pause = c.id
            if e.content and e.content.parts[0].text:
                print("  RESULT:", e.content.parts[0].text)
        if not pause or turn:
            return
        print("  APPROVER:", "yes" if confirmed else "no")
        msg = types.Content(role="user", parts=[types.Part(
            function_response=types.FunctionResponse(
                id=pause, name="adk_request_input",
                response={"confirmed": confirmed}))])


for text, ok in [("A-1001 1200", True), ("A-1002 9000", True),
                 ("A-1003 9000", False)]:
    print(f"refund {text}")
    asyncio.run(run(text, ok))
