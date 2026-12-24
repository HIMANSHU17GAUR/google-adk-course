"""An old ADK database moves to the new tables.

python old_schema.py
We make the old tables ourselves, then we call the ADK command.
"""

import asyncio
import logging
import os
import sqlite3
import subprocess

from google.adk.events import Event
from google.adk.sessions import DatabaseSessionService
from google.adk.sessions.schemas import v0
from google.genai import types
from sqlalchemy import create_engine

logging.getLogger("google_adk").setLevel("ERROR")
MOVE = [
    "adk",
    "migrate",
    "session",
    "--source_db_url=sqlite:///old.db",
    "--dest_db_url=sqlite:///new.db",
]


async def old_chat():
    """ADK sees the old tables, and goes on to use them."""
    chats = DatabaseSessionService("sqlite+aiosqlite:///old.db")
    chat = await chats.create_session(
        app_name="staydesk", user_id="asha", session_id="chat-1"
    )
    for text in ("Hello", "Is a double room free?"):
        part = types.Part(text=text)
        words = types.Content(role="user", parts=[part])
        await chats.append_event(
            chat, Event(author="user", content=words)
        )
    await chats.close()


def show(name):
    db = sqlite3.connect(name)
    rows = db.execute("SELECT count(*) FROM events").fetchone()[0]
    names = [
        r[1] for r in db.execute("PRAGMA table_info(events)")
    ]
    print(f"{name}: {rows} events, {len(names)} columns")
    more = ", ..." if names[7:] else ""
    print("    " + ", ".join(names[:7]) + more)


for file in ("old.db", "new.db"):
    if os.path.exists(file):
        os.remove(file)
v0.Base.metadata.create_all(create_engine("sqlite:///old.db"))
asyncio.run(old_chat())
show("old.db")
print("$", *MOVE[:3], "--source_db_url ... --dest_db_url ...")
done = subprocess.run(MOVE, capture_output=True, text=True)
print("exit code", done.returncode)
show("new.db")
