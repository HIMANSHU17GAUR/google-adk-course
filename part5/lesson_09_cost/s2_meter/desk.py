"""A small front desk. A stand-in model plays the model."""

from google.adk import Agent, Runner
from google.adk.apps import App
from google.adk.sessions import InMemorySessionService
from google.genai import types
from robot import Robot


def check_rooms() -> dict:
    """Free rooms and the price."""
    return {"free": 2, "total_rs": 13000}


def book_room() -> dict:
    """Books one room."""
    return {"booked": True, "id": "SD-1001"}


def hotel_rules() -> dict:
    """What the hotel documents say."""
    return {"found": True}


front_desk = Agent(
    name="front_desk",
    model=Robot(),
    tools=[check_rooms, book_room, hotel_rules],
)


async def talk(plugin, guest, hotel, says, run_config=None):
    """One message in a new chat. The page knows the hotel."""
    app = App(
        name="staydesk", root_agent=front_desk, plugins=[plugin]
    )
    service = InMemorySessionService()
    chat = await service.create_session(
        app_name="staydesk", user_id=guest, state={"hotel": hotel}
    )
    words = types.Content(
        role="user", parts=[types.Part(text=says)]
    )
    async for _ in Runner(
        app=app, session_service=service
    ).run_async(
        user_id=guest,
        session_id=chat.id,
        new_message=words,
        run_config=run_config,
    ):
        pass
