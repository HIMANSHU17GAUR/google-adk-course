"""A desk with a stand-in model. Every call costs 0.44 cents."""

import asyncio

from google.adk import Agent, Runner
from google.adk.apps import App
from google.adk.models import BaseLlm, LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types

USED = types.GenerateContentResponseUsageMetadata(
    prompt_token_count=922,  # one real turn of our course
    thoughts_token_count=244,
    candidates_token_count=88,
)


class Robot(BaseLlm):
    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        await asyncio.sleep(0.05)  # so messages can overlap
        part = types.Part(text="Of course.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part]),
            usage_metadata=USED,
            model_version="gemini-3.5-flash",
        )


def open_desk(plugin):
    app = App(
        name="staydesk",
        root_agent=Agent(name="front_desk", model=Robot()),
        plugins=[plugin],
    )
    return Runner(
        app=app,
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )


async def ask(runner, guest, chat="chat-1", text="Hello?"):
    """One message. Returns what StayDesk says."""
    words = types.Content(
        role="user", parts=[types.Part(text=text)]
    )
    async for event in runner.run_async(
        user_id=guest, session_id=chat, new_message=words
    ):
        said = event.content.parts[0].text
    return said
