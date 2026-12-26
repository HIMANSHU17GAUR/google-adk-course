"""Our own storage: a normal SQLite file, plus a line in a log for each event."""

from datetime import datetime

from google.adk.cli.service_registry import get_service_registry
from google.adk.sessions.sqlite_session_service import SqliteSessionService


class AuditSessionService(SqliteSessionService):
    async def append_event(self, session, event):
        with open("audit.log", "a") as log:
            now = f"{datetime.now():%d.%m.%Y %H:%M:%S}"
            log.write(f"{now} | {session.user_id} | {event.author} | {event.id}\n")
        return await super().append_event(session, event)


def make_service(uri: str, **kwargs):
    return AuditSessionService(uri.removeprefix("audit://"))


get_service_registry().register_session_service("audit", make_service)
