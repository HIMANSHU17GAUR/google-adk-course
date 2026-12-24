"""One saved event, as the database keeps it.

python one_event.py
A stand-in model, chats in a SQLite file. No cost.
"""

import asyncio
import json
import os
import sqlite3

from google.adk import Agent, Runner
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.adk.tools import ToolContext
from google.genai import types

from robot import Robot, calls, says


def remember(language: str, tool_context: ToolContext) -> dict:
    """Keeps the language for all chats of this guest."""
    tool_context.state["user:language"] = language
    return {"saved": True}


class Listener(Robot):
    """Calls the tool once, then says one sentence."""

    async def generate_content_async(self, request, stream=False):
        if request.contents[-1].parts[-1].function_response:
            yield says("I will write in Hindi.")
        else:
            yield calls("remember", language="Hindi")


async def main():
    if os.path.exists("one.db"):
        os.remove("one.db")
    runner = Runner(
        app_name="staydesk",
        session_service=SqliteSessionService("one.db"),
        agent=Agent(
            name="front_desk", model=Listener(), tools=[remember]
        ),
        auto_create_session=True,
    )
    part = types.Part(text="Hindi, please.")
    async for _ in runner.run_async(
        user_id="asha",
        session_id="chat-1",
        new_message=types.Content(role="user", parts=[part]),
    ):
        pass


asyncio.run(main())
with sqlite3.connect("one.db") as db:
    rows = db.execute(
        "SELECT event_data FROM events ORDER BY timestamp"
    ).fetchall()
event = json.loads(rows[2][0])
answer = event["content"]["parts"][0]["function_response"]
print("event 3 of 4, the result of the tool (stand-in model):")
print("id            ", event["id"][:13] + "...")
print("invocation_id ", event["invocation_id"][:13] + "...")
print("author        ", event["author"])
print("timestamp     ", round(event["timestamp"], 2))
print("content       ", answer["name"], answer["response"])
print("state_delta   ", event["actions"]["state_delta"])
