"""We pull the plug at five moments. What is in the file?

python moments.py
The model is a stand-in. The server and the plug are real.
"""

import asyncio
import os
import signal
import subprocess
import sys

from google.adk import Agent, Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.models import LlmResponse
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types

from robot import Robot, calls, says

CHAT = {"app_name": "staydesk", "user_id": "asha"}
MOMENTS = [
    "while the model thinks",
    "while the tool works",
    "after the tool",
    "in the middle of a sentence",
    "after the last word",
]


def plug(moment):
    """No goodbye: the program is gone at once."""
    if sys.argv[-1] == moment:
        os.kill(os.getpid(), signal.SIGKILL)


def check_rooms(room_type: str) -> dict:
    """Free rooms and the price. Here always the same answer."""
    plug("while the tool works")
    return {"free": 2, "total_rs": 13000}


class RoomRobot(Robot):
    """Asks for the tool, then answers in two pieces."""

    async def generate_content_async(self, request, stream=False):
        if not request.contents[-1].parts[-1].function_response:
            plug("while the model thinks")
            yield calls("check_rooms", room_type="seaview-double")
            return
        plug("after the tool")
        for piece in ("Yes, a double ", "room is free."):
            part = types.Part(text=piece)
            words = types.Content(role="model", parts=[part])
            yield LlmResponse(content=words, partial=True)
        yield says("Yes, a double room is free.")


async def server():
    """Answers one question, and says what the guest can read."""
    chats = SqliteSessionService("moments.db")
    await chats.create_session(**CHAT, session_id="chat-1")
    desk = Agent(
        name="front_desk", model=RoomRobot(), tools=[check_rooms]
    )
    runner = Runner(
        app_name="staydesk", agent=desk, session_service=chats
    )
    part = types.Part(text="Is a double room free?")
    async for event in runner.run_async(
        user_id="asha",
        session_id="chat-1",
        new_message=types.Content(role="user", parts=[part]),
        run_config=RunConfig(streaming_mode=StreamingMode.SSE),
    ):
        if event.partial and event.content.parts[0].text:
            print(event.content.parts[0].text, end="", flush=True)
            plug("in the middle of a sentence")
    plug("after the last word")


def kind(event):
    if event.author == "user":
        return "question"
    if event.get_function_calls():
        return "call"
    if event.get_function_responses():
        return "result"
    return "answer"


async def in_the_file():
    chats = SqliteSessionService("moments.db")
    chat = await chats.get_session(**CHAT, session_id="chat-1")
    return ", ".join(kind(event) for event in chat.events)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        asyncio.run(server())
        sys.exit("The plug was not pulled.")
    line = "{:29}{:29}{}".format
    print(line("the plug comes", "guest has read", "in the file"))
    for moment in MOMENTS:
        if os.path.exists("moments.db"):
            os.remove("moments.db")
        life = subprocess.run(
            [sys.executable, "moments.py", moment],
            capture_output=True,
            text=True,
        )
        assert life.returncode == -signal.SIGKILL, life.stderr
        has_read = life.stdout or "nothing"
        print(line(moment, has_read, asyncio.run(in_the_file())))
