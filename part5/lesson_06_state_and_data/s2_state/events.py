"""What ADK writes down for one question. And for a streamed answer?

python events.py
A stand-in model, chats in a SQLite file. No cost.
"""

import asyncio
import os

from google.adk import Agent, Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.models import LlmResponse
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types

from robot import Robot, calls

CHAT = {"app_name": "staydesk", "user_id": "asha"}
WORDS = "Yes, two double rooms are free. Shall I book one?"


def check_rooms(room_type: str) -> dict:
    """Free rooms and the price. Here always the same answer."""
    return {"free": 2, "price_rs": 6500}


class Talker(Robot):
    """Calls the tool, then answers word by word."""

    async def generate_content_async(self, request, stream=False):
        if not request.contents[-1].parts[-1].function_response:
            yield calls("check_rooms", room_type="seaview-double")
            return
        for piece in WORDS.split(" "):
            yield words(piece + " ", partial=True)
        yield words(WORDS)


def words(text, **more):
    part = types.Part(text=text)
    content = types.Content(role="model", parts=[part])
    return LlmResponse(content=content, **more)


def short(part):
    if part.function_call:
        return "call    " + part.function_call.name
    if part.function_response:
        return "result  " + str(part.function_response.response)
    return "text    " + part.text


async def main():
    if os.path.exists("events.db"):
        os.remove("events.db")
    chats = SqliteSessionService("events.db")
    chat = await chats.create_session(**CHAT)
    runner = Runner(
        app_name="staydesk",
        session_service=chats,
        agent=Agent(
            name="front_desk", model=Talker(), tools=[check_rooms]
        ),
    )
    part = types.Part(text="Is a double room free?")
    sent = 0
    async for event in runner.run_async(
        user_id="asha",
        session_id=chat.id,
        new_message=types.Content(role="user", parts=[part]),
        run_config=RunConfig(streaming_mode=StreamingMode.SSE),
    ):
        sent += bool(event.partial)
    saved = (
        await chats.get_session(**CHAT, session_id=chat.id)
    ).events
    print("saved, in this order (stand-in model):")
    for number, event in enumerate(saved, 1):
        line = short(event.content.parts[0])
        print(f"{number}  {event.author:12}{line}")
    turns = {event.invocation_id for event in saved}
    print(f"different invocation ids: {len(turns)}")
    print(f"small pieces on their way to the guest: {sent}")
    print(f"small pieces saved: {sum(bool(e.partial) for e in saved)}")


asyncio.run(main())
