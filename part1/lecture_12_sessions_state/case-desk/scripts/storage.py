"""Three places for conversations, with one word."""

import os

from google.adk.sessions import DatabaseSessionService, InMemorySessionService
from google.adk.sessions.sqlite_session_service import SqliteSessionService

POSTGRES = os.environ.get("CASES_DB", "postgresql+asyncpg://desk:only-for-this-lesson@localhost:5433/cases")


def storage(place: str, file: str = "cases.db"):
    if place == "memory":
        return InMemorySessionService()                    # in the head of the program
    if place == "file":
        return SqliteSessionService(file)                  # one file, next to the program
    if place == "database":
        return DatabaseSessionService(db_url=POSTGRES)     # a server for many programs
    raise SystemExit("memory, file or database?")
