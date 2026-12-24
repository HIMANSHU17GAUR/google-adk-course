"""A restart while the guest is thinking. A stand-in, no Gemini.

    python pause.py ask      asks the question, then the program ends
    python pause.py yes      a new program brings the yes
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from desk import ASK, reply, typed
from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types
from stand_in import WISH, StandIn
from staydesk.agent import root_agent
from staydesk.hotel_db import connect, create

GUEST = {"user_id": "guest", "session_id": "chat-1"}


def show(who, text):
    print(f"process {os.getpid()}  {who:<9} {text}")


def start(part):
    """What the guest says, and what the stand-in model answers."""
    if part == "ask":
        show("guest", "Please book it")
        form = types.Part.from_function_call(name="booking", args=WISH)
        return typed("Please book it"), form
    show("guest", "Yes")
    question = types.FunctionCall(**json.loads(
        Path("open.json").read_text()))
    return reply(question, "Yes"), types.Part(text="Your room is booked.")


async def main(part):
    if part == "ask":                    # a new hotel, a new chat
        create("try.db").close()
        Path("chat.db").unlink(missing_ok=True)
    chats = SqliteSessionService(db_path="chat.db")
    if part == "ask":
        await chats.create_session(app_name="staydesk", **GUEST)

    message, answer = start(part)
    desk = root_agent.clone(update={"model": StandIn(answers=[answer])})
    runner = Runner(app_name="staydesk", agent=desk, session_service=chats)
    async for event in runner.run_async(**GUEST, new_message=message):
        for call in event.get_function_calls():
            if call.name == ASK:         # keep the id of the question
                Path("open.json").write_text(json.dumps(
                    {"id": call.id, "name": ASK}))
                text = call.args["message"]
                show("workflow", text[text.index("Rs"):])
        for result in event.get_function_responses():
            show("booking", result.response)

    with connect("try.db") as db:
        count = db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    show("bookings", count)


if __name__ == "__main__":
    if sys.argv[1:] not in (["ask"], ["yes"]):
        sys.exit("Use: python pause.py ask    or: python pause.py yes")
    if sys.argv[1] == "yes" and not Path("open.json").exists():
        sys.exit("No open question. First run: python pause.py ask")
    asyncio.run(main(sys.argv[1]))
