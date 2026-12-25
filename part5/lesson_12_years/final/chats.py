"""Where the chats live, and the runner with all its guards."""

from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import (
    DatabaseSessionService,
    InMemorySessionService,
)
from settings import settings
from staydesk.agent import root_agent
from staydesk.care import Care
from staydesk.guards import MAX_CALLS, NoLinks
from staydesk.logbook import Logbook

NAMES = {"app_name": "staydesk", "user_id": "guest"}
LIVE = RunConfig(
    streaming_mode=StreamingMode.SSE, max_llm_calls=MAX_CALLS
)

if settings.chats_db == "memory":
    service = InMemorySessionService()  # only for our tests
else:
    service = DatabaseSessionService(settings.chats_db)
runner = Runner(
    app=App(
        name="staydesk",
        root_agent=root_agent,
        plugins=[Logbook(), Care(), NoLinks()],
    ),
    session_service=service,
)


async def open_chat(chat_id):
    names = {**NAMES, "session_id": chat_id}
    return await service.get_session(
        **names
    ) or await service.create_session(**names)
