"""ADK asks for a yes before a tool runs. A stand-in, no Gemini."""
import asyncio
import logging
import os

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools import FunctionTool
from google.genai import types
from hotel_db import create, nights
from stand_in import StandIn
from tools import book_room, problem_with


def long_stay(arrive, leave, **rest):
    if problem_with(arrive, leave):
        return False                     # book_room says why
    return len(list(nights(arrive, leave))) > 3


always = FunctionTool(book_room, require_confirmation=True)
only_long = FunctionTool(book_room,
                         require_confirmation=long_stay)


ASK = "adk_request_confirmation"         # ADK waits for a person


async def book(tool, leave):
    """One booking. If ADK asks, the guest says yes."""
    wish = {"room_type": "garden-double", "arrive": "2027-01-08",
            "leave": leave, "name": "Asha", "email": "asha@example.com"}
    actor = StandIn(answers=[
        types.Part.from_function_call(name="book_room", args=wish),
        types.Part(text="Done.")])
    runner = InMemoryRunner(app_name="confirm", agent=Agent(
        name="front_desk", model=actor, tools=[tool]))
    chat = await runner.session_service.create_session(
        app_name="confirm", user_id="guest")
    message = types.Part(text="Please book it")
    while message:
        new = types.Content(role="user", parts=[message])
        message = None
        async for event in runner.run_async(
                user_id="guest", session_id=chat.id, new_message=new):
            for call in event.get_function_calls():
                if call.name == ASK:
                    print("  ADK asks, and the guest says yes")
                    message = types.Part(
                        function_response=types.FunctionResponse(
                            id=call.id, name=ASK,
                            response={"confirmed": True}))
            for result in event.get_function_responses():
                if result.name == "book_room" and not message:
                    print(" ", result.response)


async def main():
    for name, tool, leave in [("always, 2 nights", always, "2027-01-10"),
                              ("only_long, 2 nights", only_long, "2027-01-10"),
                              ("only_long, 5 nights", only_long, "2027-01-13")]:
        print(name)
        await book(tool, leave)


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)    # only our own lines
    os.environ["STAYDESK_DB"] = "confirm.db"
    create("confirm.db").close()
    asyncio.run(main())
