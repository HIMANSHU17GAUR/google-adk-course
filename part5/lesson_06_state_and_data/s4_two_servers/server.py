"""One server process. It answers one message, and it ends.

It waits for the word "go", so that two can start together.
"""

import asyncio
import sys

import psycopg
from google.adk import Agent, Runner
from google.adk.errors import StaleSessionError
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from pg import url
from robot import Robot, says

LOCK = "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))"


class SlowRobot(Robot):
    """Thinks for one second, like a quick real model."""

    async def generate_content_async(self, request, stream=False):
        await asyncio.sleep(1)
        yield says(
            "answer to: " + request.contents[-1].parts[0].text
        )


async def answer(chat_id, text):
    chats = DatabaseSessionService(url("s4", "+asyncpg"))
    desk = Agent(name="front_desk", model=SlowRobot())
    runner = Runner(
        app_name="staydesk", agent=desk, session_service=chats
    )
    part = types.Part(text=text)
    said = types.Content(role="user", parts=[part])
    async for event in runner.run_async(
        user_id="asha", session_id=chat_id, new_message=said
    ):
        pass  # to the end, or ADK writes "aborted" into the chat
    return event.content.parts[0].text


async def with_a_lock(chat_id, text):
    """All servers use one lock for each chat, in PostgreSQL."""
    async with await psycopg.AsyncConnection.connect(
        url("s4")
    ) as db:
        await db.execute(LOCK, [chat_id])  # wait for our turn
        return await answer(chat_id, text)
    # the lock goes away when this transaction ends


async def main(way, chat_id, text):
    print("ready", flush=True)
    sys.stdin.readline()  # the word "go"
    work = with_a_lock if way == "lock" else answer
    try:
        print("the guest reads:", await work(chat_id, text))
    except StaleSessionError as problem:
        print("ERROR:", type(problem).__name__)


asyncio.run(main(*sys.argv[1:]))
