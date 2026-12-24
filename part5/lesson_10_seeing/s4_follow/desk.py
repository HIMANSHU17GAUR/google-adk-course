"""StayDesk with a real PostgreSQL and a stand-in model."""

import psycopg
from google.adk import Agent
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from logbook import Logbook
from opentelemetry import propagate, trace
from robot import Robot

DB = "host=127.0.0.1 port=55830 user=owner dbname=staydesk"
tracer = trace.get_tracer("staydesk")
SQL = """SELECT COUNT(*), MIN(free), SUM(price) FROM stock
 WHERE room_type = %s AND night >= %s AND night < %s"""


def signed(sql):
    """Writes the trace into the query. The database logs it."""
    note = {}
    propagate.inject(note)
    if not note:
        return sql
    return f"{sql} /*traceparent='{note['traceparent']}'*/"


async def check_rooms(room_type: str, arrive: str, leave: str):
    """Free rooms and the price for a stay."""
    with tracer.start_as_current_span("database free rooms"):
        db = await psycopg.AsyncConnection.connect(DB)
        async with db:
            found = await db.execute(
                signed(SQL), (room_type, arrive, leave)
            )
            nights, free, price = await found.fetchone()
    if not nights:
        return {"error": "Unknown room type, or not on sale yet."}
    return {"free": free, "total_rs": int(price)}


front_desk = Agent(
    name="front_desk", model=Robot(speed=2), tools=[check_rooms]
)
runner = InMemoryRunner(
    app=App(
        name="staydesk",
        root_agent=front_desk,
        plugins=[Logbook()],
    )
)
