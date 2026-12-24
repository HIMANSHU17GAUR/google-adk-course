"""A small StayDesk with a stand-in model."""

import asyncio
import sqlite3

from google.adk import Agent, Workflow
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types
from opentelemetry import trace
from robot import Robot

tracer = trace.get_tracer("staydesk")
hotel = sqlite3.connect(":memory:", check_same_thread=False)
hotel.executescript("""
CREATE TABLE stock (room_type, night, free, price);
INSERT INTO stock VALUES
  ('garden-double', '2027-01-08', 4, 4200),
  ('garden-double', '2027-01-09', 2, 4200);""")
PETS = "Yes, dogs up to 10 kg are welcome. It is Rs 800 a night."


async def check_rooms(room_type: str, arrive: str, leave: str):
    """Free rooms and the price for a stay."""
    with tracer.start_as_current_span("database free rooms") as s:
        await asyncio.sleep(0.02)  # a database is never at zero
        nights, free, price = hotel.execute(
            "SELECT COUNT(*), MIN(free), SUM(price) FROM stock"
            " WHERE room_type = ? AND night >= ? AND night < ?",
            (room_type, arrive, leave),
        ).fetchone()
        s.set_attribute("db.response.returned_rows", 1)
    if not nights:
        return {"error": "Unknown room type, or not on sale yet."}
    return {"free": free, "total_rs": price}


def hand_over(wish: str) -> dict:
    """Ask a person for help."""
    return {"result": "A person answers here in 15 minutes."}


async def look_up(node_input: str):
    """Finds the section. The waiting plays the search."""
    await asyncio.sleep(0.4)
    return f"Section: Pets\n{PETS}"


model = Robot()
reader = Agent(name="reader", model=model)
answering = Workflow(
    name="answering",
    description="Answers questions about the hotel.",
    input_schema=str,
    edges=[("START", look_up, reader)],
)
front_desk = Agent(
    name="front_desk",
    model=model,
    tools=[check_rooms, answering, hand_over],
)


async def ask(question, *plugins, run_config=None):
    """A new guest asks once. Returns the last words."""
    app = App(
        name="staydesk", root_agent=front_desk, plugins=plugins
    )
    runner, said = InMemoryRunner(app=app), ""
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="asha"
    )
    async for event in runner.run_async(
        user_id="asha",
        session_id=chat.id,
        new_message=types.UserContent(question),
        run_config=run_config,
    ):
        for part in event.content.parts if event.content else []:
            said = part.text or said
    return said
