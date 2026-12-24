"""Which chats still wait for a yes? Ask before every release.

python waiting.py
"""

import asyncio
import os
import tempfile

import versions as v
from google.adk import Runner
from google.adk.sessions import sqlite_session_service as sqlite
from staydesk.hotel_db import create

APP = "staydesk"
BOX = tempfile.mkdtemp()
os.environ["STAYDESK_DB"] = BOX + "/hotel.db"


def waits_for(chat):
    """The name of the tool that waits in this chat, or None."""
    waiting = {}
    for event in chat.events:
        for call in event.get_function_calls():
            name = call.name
            if name == "adk_request_confirmation":
                name = call.args["originalFunctionCall"]["name"]
            waiting[call.id] = name
        for answer in event.get_function_responses():
            waiting.pop(answer.id, None)
    names = [n for n in waiting.values() if "adk_" not in n]
    return names[0] if names else None


async def look(chats):
    """All chats in the database, one after the other."""
    found = await chats.list_sessions(app_name=APP)
    for short in found.sessions:
        chat = await chats.get_session(
            app_name=APP,
            user_id=short.user_id,
            session_id=short.id,
        )
        yield short.user_id, waits_for(chat)


async def main():
    create(os.environ["STAYDESK_DB"]).close()
    chats = sqlite.SqliteSessionService(BOX + "/chats.db")
    runner = Runner(
        app_name=APP,
        agent=v.desk(v.flow()),
        session_service=chats,
    )
    for guest, text in (
        ("asha", "Please book it."),
        ("ravi", "Hello"),
        ("meera", "I want to book."),
    ):
        chat = await chats.create_session(
            app_name=APP, user_id=guest
        )
        await runner.run_debug(
            text, user_id=guest, session_id=chat.id, quiet=True
        )
    print("three chats, stand-in model")
    print("guest   waits for a yes to")
    waiting = 0
    async for guest, tool in look(chats):
        print(f"{guest:<8}{tool or '-'}")
        waiting += tool is not None
    print(f"{waiting} chats wait: the old name must stay for now")


if __name__ == "__main__":
    asyncio.run(main())
