"""Plays the manager: answers the pause with a Decision."""
import asyncio
import json
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

from expense_approval.agent import root_agent


def show(e):
    for c in e.get_function_calls():
        if c.name == "adk_request_input":
            print("PAUSED:", c.args["message"])
            print("  payload:", json.dumps(c.args["payload"]))
            return c.id
    parts = e.content.parts if e.content else None
    if parts and parts[0].text and e.author != "read":
        print("RESULT:", parts[0].text)


async def main(claim, answer):
    r = InMemoryRunner(agent=root_agent, app_name="exp")
    s = await r.session_service.create_session(
        app_name="exp", user_id="u")
    pause = None
    msg = types.Content(role="user",
                        parts=[types.Part(text=claim)])
    async for e in r.run_async(user_id="u", session_id=s.id,
                               new_message=msg):
        pause = show(e) or pause
    if not pause:
        return
    print("MANAGER ANSWERS:", answer)
    reply = types.Content(role="user", parts=[types.Part(
        function_response=types.FunctionResponse(
            id=pause, name="adk_request_input",
            response=json.loads(answer)))])
    async for e in r.run_async(user_id="u", session_id=s.id,
                               new_message=reply):
        show(e)


asyncio.run(main(sys.argv[1], sys.argv[2]))
