"""Four places where a chat can live."""

from google.adk.sessions import (
    DatabaseSessionService,
    InMemorySessionService,
)
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)

from pg import url

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}
SQLITE = "sqlite+aiosqlite:///database.db"
POSTGRES = url("s1", "+asyncpg")
PLACES = {
    "memory": lambda: InMemorySessionService(),
    "sqlite file": lambda: SqliteSessionService("chats.db"),
    "database, sqlite": lambda: DatabaseSessionService(SQLITE),
    "database, postgres": lambda: DatabaseSessionService(
        POSTGRES
    ),
}
