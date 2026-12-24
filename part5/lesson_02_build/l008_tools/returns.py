"""What does the model read after a tool? A stand-in, no Gemini."""
import asyncio
import logging
import os

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from hotel_db import create

os.environ["STAYDESK_DB"] = "returns.db"
from tools import check_rooms                      # noqa: E402

logging.disable(logging.CRITICAL)      # only our own lines


def give_text():
    """Gives back a plain text."""
    return "SD-1001"


def give_nothing():
    """Gives back nothing."""


def crash():
    """Fails with a Python error."""
    raise RuntimeError("disk full")


class StandIn(BaseLlm):
    """Plays the model: calls one tool, then prints what it reads."""
    model: str = "stand-in"
    label: str
    tool: str
    args: dict

    async def generate_content_async(self, llm_request, stream=False):
        got = llm_request.contents[-1].parts[0].function_response
        if got:
            print(f"{self.label:18} {str(got.response)[:66]}")
            part = types.Part(text="ok")
        else:
            part = types.Part.from_function_call(name=self.tool,
                                                 args=self.args)
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


async def play(label, tool, args):
    agent = Agent(name="front_desk",
                  model=StandIn(label=label, tool=tool, args=args),
                  tools=[check_rooms, give_text, give_nothing, crash])
    runner = InMemoryRunner(agent=agent, app_name="returns")
    chat = await runner.session_service.create_session(
        app_name="returns", user_id="guest")
    hello = types.Content(role="user", parts=[types.Part(text="Hi")])
    try:
        async for _ in runner.run_async(user_id="guest", session_id=chat.id,
                                        new_message=hello):
            pass
    except Exception as error:
        print(f"{label:18} the run stops: {type(error).__name__} {error}")


STAY = {"room_type": "seaview-double",
        "arrive": "2027-01-08", "leave": "2027-01-10"}
NO_LEAVE = {"room_type": "seaview-double", "arrive": "2027-01-08"}

if __name__ == "__main__":
    create("returns.db").close()
    for case in [("a dictionary", "check_rooms", STAY),
                 ("a plain text", "give_text", {}),
                 ("nothing", "give_nothing", {}),
                 ("a missing date", "check_rooms", NO_LEAVE),
                 ("a wrong name", "cancel_room", {}),
                 ("a Python error", "crash", {})]:
        asyncio.run(play(*case))
