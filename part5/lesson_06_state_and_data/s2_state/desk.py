"""A desk with one tool that writes four notes."""

from google.adk import Agent, Runner
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.adk.tools import ToolContext
from google.genai import types

from robot import Robot, calls, says

NOTES = {
    "room": "family",  # no prefix: only this chat
    "user:language": "Hindi",  # all chats of this guest
    "app:pool": "closed",  # everybody
    "temp:code": "4711",  # only until this answer ends
}
same_answer = {}  # what the state is, right after the tool


def take_notes(tool_context: ToolContext):
    """Writes the four notes."""
    tool_context.state.update(NOTES)
    return {"saved": True}


def after_the_tool(callback_context):
    same_answer.update(callback_context.state.to_dict())


class NoteTaker(Robot):
    """Calls the tool once, and then it says that it is done."""

    async def generate_content_async(self, request, stream=False):
        part = request.contents[-1].parts[-1]
        if part.function_response:
            yield says("Noted.")
        else:
            yield calls("take_notes")


chats = SqliteSessionService("chats.db")
runner = Runner(
    app_name="staydesk",
    session_service=chats,
    auto_create_session=True,
    agent=Agent(
        name="front_desk",
        model=NoteTaker(),
        tools=[take_notes],
        after_agent_callback=after_the_tool,
    ),
)


async def say(user, chat_id, text):
    """One message of a guest."""
    part = types.Part(text=text)
    words = types.Content(role="user", parts=[part])
    async for _ in runner.run_async(
        user_id=user, session_id=chat_id, new_message=words
    ):
        pass
