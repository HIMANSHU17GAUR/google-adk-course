# /// script
# requires-python = ">=3.12"
# dependencies = ["google-adk==1.21.0", "sqlalchemy>=2,<3", "aiosqlite", "greenlet"]
# ///
"""Runs with ADK 1.21 from last year, and writes a database in the old form."""

import asyncio

from google.adk import version
from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService
from google.genai import types


async def main():
    sessions = DatabaseSessionService("sqlite+aiosqlite:///old/last_year.db")
    session = await sessions.create_session(app_name="case_desk", user_id="ana", session_id="ana-monday",
                                            state={"order": 1042, "user:name": "Ana"})
    await sessions.append_event(session, Event(
        author="user", invocation_id="one", content=types.UserContent("The zip of my jacket is broken."),
        actions=EventActions(state_delta={"problem": "broken zip"})))
    print("written with ADK", version.__version__)


asyncio.run(main())
