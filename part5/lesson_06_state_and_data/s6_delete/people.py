"""Chats of two guests, and a search through every table."""

import time

import psycopg
from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService
from google.genai import types
from psycopg import sql

from pg import fresh, url

APP = "staydesk"
DAY = 24 * 60 * 60
CHATS = [  # guest, chat, age in days
    ("asha", "old-asha", 45),
    ("asha", "new-asha", 2),
    ("ravi", "old-ravi", 31),
    ("ravi", "new-ravi", 1),
]
TABLES = """
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' ORDER BY 1"""


def open_chats():
    return DatabaseSessionService(url("s6", "+asyncpg"))


async def fill():
    """Four chats of different age, and the hotel's tables."""
    with psycopg.connect(fresh("s6")) as db:
        db.execute(open("hotel.sql").read())
    chats = open_chats()
    for guest, chat_id, days in CHATS:
        chat = await chats.create_session(
            app_name=APP, user_id=guest, session_id=chat_id
        )
        email = f"{guest}@example.com"
        text = f"I am {guest.title()}, {email}"
        part = types.Part(text=text)
        note = {"user:email": email}  # for all chats of the guest
        await chats.append_event(
            chat,
            Event(
                author="user",
                timestamp=time.time() - days * DAY,
                content=types.Content(role="user", parts=[part]),
                actions=EventActions(state_delta=note),
            ),
        )
    return chats


def where_is(word):
    """Table by table: how many rows still know this word?"""
    found = {}
    with psycopg.connect(url("s6")) as db:
        for (table,) in db.execute(TABLES).fetchall():
            # t::text is the whole row as one piece of text
            ask = sql.SQL(
                "SELECT count(*) FROM {} t WHERE t::text ILIKE %s"
            ).format(sql.Identifier(table))
            rows = db.execute(ask, [f"%{word}%"]).fetchone()[0]
            if rows:
                found[table] = rows
    return found
