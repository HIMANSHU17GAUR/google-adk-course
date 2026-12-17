"""A safety cap: stop an agent that never stops calling."""
import asyncio
import logging

from google.adk.agents import Agent, RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types


def check_parcel() -> dict:
    """Check where the parcel is."""
    return {"status": "still on the way, check again"}


agent = Agent(
    name="anxious_tracker",
    model="gemini-2.5-flash",
    instruction="Call check_parcel again and again until "
                "the parcel is delivered.",
    tools=[check_parcel],
)


async def main():
    runner = InMemoryRunner(agent=agent, app_name="parcel")
    s = await runner.session_service.create_session(
        app_name="parcel", user_id="u1")
    msg = types.Content(role="user",
                        parts=[types.Part(text="Track it.")])
    calls = 0
    try:
        async for e in runner.run_async(
                user_id="u1", session_id=s.id,
                new_message=msg,
                run_config=RunConfig(max_llm_calls=4)):
            if e.get_function_calls():
                calls += 1
                print(f"model call {calls}: check_parcel()")
    except Exception as err:
        print(f"Stopped: {type(err).__name__}: {err}")


logging.disable(logging.CRITICAL)  # hide ADK's own error log
asyncio.run(main())
