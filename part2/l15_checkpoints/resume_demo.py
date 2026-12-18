"""Pause for a manager, answer, and count what ran."""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from replay_demo.agent import COUNT, root_agent


async def main():
    runner = InMemoryRunner(agent=root_agent, app_name="demo")
    s = await runner.session_service.create_session(
        app_name="demo", user_id="u")
    ask = types.Content(
        role="user", parts=[types.Part(text="order A-1002")])
    pause_id = None
    async for e in runner.run_async(
            user_id="u", session_id=s.id, new_message=ask):
        for c in e.get_function_calls():
            if c.name == "adk_request_input":
                pause_id = c.args["interruptId"]
                print("PAUSED:", c.args["message"])
    print("counts after pause: ", COUNT)

    reply = types.Content(role="user", parts=[types.Part(
        function_response=types.FunctionResponse(
            id=pause_id, name="adk_request_input",
            response={"result": "approve"}))])
    async for e in runner.run_async(
            user_id="u", session_id=s.id, new_message=reply):
        if e.output:
            print("RESULT:", e.output)
    print("counts after resume:", COUNT)


asyncio.run(main())
