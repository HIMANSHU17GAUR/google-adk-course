"""2,000 chats with 20 lines each, in the real tables of ADK."""

import asyncio

import psycopg
from google.adk.sessions import DatabaseSessionService

from pg import fresh, url

CHATS = """
INSERT INTO sessions
SELECT 'staydesk', 'guest-' || n, 'chat-' || n, '{}',
       now(), now()
FROM generate_series(1, 2000) AS n"""
LINES = """
INSERT INTO events
SELECT 'line-' || k, 'staydesk', 'guest-' || n, 'chat-' || n,
       'turn-' || k / 2, now(),
       json_build_object('author', 'user', 'text',
                         md5(n || '-' || k) || md5(k || '-' || n))
FROM generate_series(1, 2000) AS n, generate_series(1, 20) AS k"""


def fill(name):
    """A new database with invented chats. No model."""

    async def tables():
        chats = DatabaseSessionService(url(name, "+asyncpg"))
        await chats.prepare_tables()
        await chats.close()

    fresh(name)
    asyncio.run(tables())
    with psycopg.connect(url(name)) as db:
        db.execute(CHATS)
        db.execute(LINES)


def check(name):
    """For each table: how many rows, and one checksum of all."""
    ask = """
    SELECT count(*), left(md5(string_agg(md5(t::text), ''
           ORDER BY md5(t::text))), 12) FROM {} t"""
    names = "adk_internal_metadata", "sessions", "events"
    with psycopg.connect(url(name)) as db:
        return {
            table: db.execute(ask.format(table)).fetchone()
            for table in names
        }
