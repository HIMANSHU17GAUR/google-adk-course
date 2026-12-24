"""StayDesk with a robot, a real tool, and chats in PostgreSQL."""

from google.adk import Agent, Runner
from google.adk.sessions import DatabaseSessionService
from google.adk.tools import ToolContext
from google.genai import types

from pg import url
from robot import Robot, calls, says

ANSWER = (
    "Yes, a double room at Seaview is free for your two nights. "
    "It costs 6,500 rupees a night, so 13,000 rupees in total. "
    "Shall I book it for you?"
)


def check_rooms(room_type: str, arrive: str, leave: str) -> dict:
    """Free rooms and the price. Here always the same answer."""
    return {"free": 2, "price_rs": 6500, "total_rs": 13000}


def remember(language: str, tool_context: ToolContext) -> dict:
    """Keeps the language of this guest for all chats."""
    tool_context.state["user:language"] = language
    tool_context.state["app:season"] = "winter"
    return {"saved": True}


class RoomRobot(Robot):
    """Uses a tool when the guest writes room or Hindi."""

    async def generate_content_async(self, request, stream=False):
        text = request.contents[-1].parts[-1].text or ""
        if "Hindi" in text:
            yield calls("remember", language="Hindi")
        elif "room" in text:
            stay = {"arrive": "2027-01-08", "leave": "2027-01-10"}
            yield calls(
                "check_rooms", room_type="seaview-double", **stay
            )
        else:
            yield says(ANSWER)


def open_desk(name):
    """One runner on the database `name`."""
    chats = DatabaseSessionService(url(name, "+asyncpg"))
    desk = Agent(
        name="front_desk",
        model=RoomRobot(),
        tools=[check_rooms, remember],
    )
    return Runner(
        app_name="staydesk",
        agent=desk,
        session_service=chats,
        auto_create_session=True,
    )


async def say(runner, user, chat_id, text):
    """One message of a guest, with the whole answer."""
    part = types.Part(text=text)
    words = types.Content(role="user", parts=[part])
    async for _ in runner.run_async(
        user_id=user, session_id=chat_id, new_message=words
    ):
        pass
