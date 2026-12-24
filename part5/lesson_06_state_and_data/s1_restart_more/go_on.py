"""Can ADK go on alone after a crash? And what is the price?

python go_on.py
The model is a stand-in. The server and the plug are real.
"""

import asyncio
import os
import signal
import subprocess
import sys

from google.adk import Agent, Runner
from google.adk.apps import App, ResumabilityConfig
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types

from robot import Robot, calls, says

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}


def check_rooms(room_type: str) -> dict:
    """Free rooms. The first server dies in the middle."""
    print("  the tool starts", flush=True)
    if "first" in sys.argv:
        os.kill(os.getpid(), signal.SIGKILL)
    return {"free": 2, "total_rs": 13000}


class RoomRobot(Robot):
    async def generate_content_async(self, request, stream=False):
        print("  the model is asked", flush=True)
        if request.contents[-1].parts[-1].function_response:
            yield says("Yes, a double room is free.")
        else:
            yield calls("check_rooms", room_type="seaview-double")


def desk_app():
    """The agent, and the switch for going on."""
    desk = Agent(
        name="front_desk", model=RoomRobot(), tools=[check_rooms]
    )
    return App(
        name="staydesk",
        root_agent=desk,
        resumability_config=ResumabilityConfig(is_resumable=True),
    )


async def open_work(chats):
    """The number of the work that nobody has finished."""
    chat = await chats.get_session(**CHAT)
    return {"invocation_id": chat.events[-1].invocation_id}


async def server(what):
    chats = SqliteSessionService("go_on.db")
    runner = Runner(app=desk_app(), session_service=chats)
    if what == "first":
        await chats.create_session(**CHAT)
        part = types.Part(text="Is a double room free?")
        words = types.Content(role="user", parts=[part])
        todo = {"new_message": words}
    else:
        todo = await open_work(chats)  # and no new message
    async for event in runner.run_async(
        user_id="asha", session_id="chat-1", **todo
    ):
        if event.is_final_response() and event.content:
            print("  answer:", event.content.parts[0].text)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        asyncio.run(server(sys.argv[1]))
        sys.exit()
    if os.path.exists("go_on.db"):
        os.remove("go_on.db")
    for what in ("first", "second"):
        print(what, "server", flush=True)
        subprocess.run([sys.executable, "go_on.py", what])
