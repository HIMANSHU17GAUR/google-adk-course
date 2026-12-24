"""A chat, a killed server, a new server. What is left?

python keep_chat.py
"""

import asyncio
import os
import signal
import subprocess
import sys

from google.adk import Agent, Runner
from google.genai import types

from pg import fresh
from places import CHAT, PLACES
from robot import Robot

LINES = ["I am Asha.", "Is a double room free?", "Thank you."]


async def server(place, talk):
    """One life of a server: it talks, or it only reads."""
    chats = PLACES[place]()
    if talk:
        await chats.create_session(**CHAT)
        desk = Agent(name="front_desk", model=Robot())
        runner = Runner(
            app_name="staydesk", agent=desk, session_service=chats
        )
        for line in LINES:
            said = types.Content(
                role="user", parts=[types.Part(text=line)]
            )
            async for _ in runner.run_async(
                user_id="asha",
                session_id="chat-1",
                new_message=said,
            ):
                pass  # the answer is in the chat now
    chat = await chats.get_session(**CHAT)
    print(len(chat.events) if chat else "no chat", flush=True)
    await asyncio.sleep(60 if talk else 0)  # wait for the kill


def life(place, job):
    """Starts a server, reads its answer, pulls the plug."""
    child = subprocess.Popen(
        [sys.executable, "keep_chat.py", place, job],
        stdout=subprocess.PIPE,
        text=True,
    )
    seen = child.stdout.readline().strip()
    child.send_signal(signal.SIGKILL)
    child.wait()
    return child.pid, seen


if __name__ == "__main__":
    if len(sys.argv) == 3:
        asyncio.run(server(sys.argv[1], sys.argv[2] == "talk"))
        sys.exit()
    fresh("s1")
    for old in ("chats.db", "database.db"):
        if os.path.exists(old):
            os.remove(old)
    print("3 messages, 3 answers (stand-in model), then a kill")
    print("events in the chat     server 1  server 2")
    for place in PLACES:
        (one, before), (two, after) = (
            life(place, "talk"),
            life(place, "read"),
        )
        assert one != two  # really two processes
        print(f"{place:21}{before:>10}{after:>10}")
