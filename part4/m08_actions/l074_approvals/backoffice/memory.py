"""Two memory services for the agent's long-term memory.

SharedMemory is a common mistake: one memory for the whole
team, so anything one person said can come back to anyone.
SafeMemory keeps each person's memory apart, and removes
contact details and card or ID numbers before saving."""
from google.adk.memory import InMemoryMemoryService

from . import pii

DROP = {"EMAIL", "PHONE", "CARD", "PAN", "AADHAAR"}


def redact(text):
    for kind, value in pii.find(text):
        if kind in DROP:
            text = text.replace(value, f"[{kind} removed]")
    return text


class SharedMemory(InMemoryMemoryService):
    """The mistake: every user reads and writes 'team'."""

    async def add_session_to_memory(self, session):
        team = session.model_copy(update={"user_id": "team"})
        await super().add_session_to_memory(team)

    async def search_memory(self, *, app_name, user_id,
                            query):
        return await super().search_memory(
            app_name=app_name, user_id="team", query=query)


class SafeMemory(InMemoryMemoryService):
    """Per user, and contact details removed before saving."""

    async def add_session_to_memory(self, session):
        clean = session.model_copy(deep=True)
        for event in clean.events:
            for part in (event.content.parts or []
                         if event.content else []):
                if part.text:
                    part.text = redact(part.text)
        await super().add_session_to_memory(clean)
