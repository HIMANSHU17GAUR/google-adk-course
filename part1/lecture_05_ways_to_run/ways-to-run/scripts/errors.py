"""Four things that go wrong in real life, and how a program sees them."""

import asyncio
import sys

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

load_dotenv()


def get_parcel(number: str) -> dict:
    """Finds a parcel."""
    raise ConnectionError("The parcel system does not answer")


CASES = {
    "model": Agent(name="a", model="gemini-3.8-flsh"),
    "tool": Agent(name="b", model="gemini-3.8-flash", tools=[get_parcel]),
    "short": Agent(
        name="c",
        model="gemini-3.8-flash",
        generate_content_config=types.GenerateContentConfig(max_output_tokens=200),
    ),
    "session": Agent(name="d", model="gemini-3.8-flash"),
}


async def main(case: str):
    runner = InMemoryRunner(agent=CASES[case])
    runner.auto_create_session = case != "session"
    text = types.Part(text="Where is parcel A100? Explain each step in 300 words.")
    message = types.Content(role="user", parts=[text])
    answer = ""
    try:
        async for event in runner.run_async(
            user_id="anna", session_id="s1", new_message=message
        ):
            if event.error_code:
                print("ERROR EVENT:", event.error_code, "|", event.error_message[:60])
            if event.is_final_response() and event.content:
                answer = event.content.parts[-1].text or ""
            if event.finish_reason and event.finish_reason.name != "STOP":
                print("NOT COMPLETE:", event.finish_reason.name)
    except Exception as error:
        print("EXCEPTION:", type(error).__name__, "|", str(error)[:60])
    print("Characters in the answer:", len(answer))


asyncio.run(main(sys.argv[1]))
