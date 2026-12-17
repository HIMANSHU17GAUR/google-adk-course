"""Run the teller agent from your own Python program."""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from teller.agent import root_agent


async def main():
    runner = InMemoryRunner(agent=root_agent, app_name="bank")
    session = await runner.session_service.create_session(
        app_name="bank", user_id="asha")
    question = types.Content(
        role="user",
        parts=[types.Part(text="What is the balance of 42?")])

    async for event in runner.run_async(
            user_id="asha", session_id=session.id,
            new_message=question):
        parts = event.content.parts if event.content else []
        for part in parts:
            if part.function_call:
                print("TOOL CALL  ", part.function_call.name,
                      part.function_call.args)
            elif part.function_response:
                print("TOOL RESULT",
                      part.function_response.response)
            elif part.text:
                print("ANSWER     ", part.text.strip())


asyncio.run(main())
