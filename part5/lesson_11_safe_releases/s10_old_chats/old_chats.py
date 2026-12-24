"""StayDesk waits for a yes. Meanwhile, we release new code.

python old_chats.py
"""

import asyncio
import os
import tempfile
import time

from cases import CASES
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from staydesk.hotel_db import connect, create

os.environ["STAYDESK_DB"] = tempfile.mkdtemp() + "/hotel.db"


def rooms():
    with connect(os.environ["STAYDESK_DB"]) as db:
        return len(
            db.execute("SELECT id FROM bookings").fetchall()
        )


async def turn(agent, chats, message):
    """One message. Returns the question that waits for a yes."""
    runner = Runner(
        app_name="staydesk", agent=agent, session_service=chats
    )
    waits = None
    async for event in runner.run_async(
        user_id="asha", session_id="chat", new_message=message
    ):
        for call in event.get_function_calls():
            if call.id in event.long_running_tool_ids:
                waits = call
    return waits


async def say_yes(agent, chats, question):
    """What does Asha see after her yes?"""
    form = {"result": "yes"}  # for a workflow
    if question.name == "adk_request_confirmation":
        form = {"confirmed": True}
    answer = types.FunctionResponse(
        id=question.id, name=question.name, response=form
    )
    part = types.Part(function_response=answer)
    message = types.Content(role="user", parts=[part])
    before = rooms()
    try:
        again = await turn(agent, chats, message)
    except Exception as problem:
        return question, type(problem).__name__
    if rooms() > before:
        return None, "booked"
    return again, "asked again" if again else "not booked"


async def one_case(old, new):
    create(os.environ["STAYDESK_DB"]).close()
    chats = InMemorySessionService()
    await chats.create_session(
        app_name="staydesk", user_id="asha", session_id="chat"
    )
    wish = types.UserContent("Please book it.")
    question = await turn(old, chats, wish)
    seen = []
    while question and len(seen) < 2:  # she says yes twice
        question, news = await say_yes(new, chats, question)
        seen.append(news)
    return seen + ["-"] * (2 - len(seen))


async def main():
    print("A chat waits for a yes, stand-in model")
    print(
        f"{'what is new':<35}{'1st yes':<14}{'2nd yes':<29}rooms"
    )
    for name, (old, new) in CASES.items():
        start = time.perf_counter()
        first, second = await one_case(old, new)
        took = time.perf_counter() - start
        late = f", {took:.0f} s" if took > 5 else ""
        print(
            f"{name:<35}{first:<14}{second + late:<29}{rooms()}"
        )


if __name__ == "__main__":
    asyncio.run(main())
