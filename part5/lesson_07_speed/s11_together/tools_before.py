"""StayDesk's two tools, as we wrote them first."""

import asyncio
from pathlib import Path

from db import connect
from google.adk import Agent, Workflow
from robot import Robot
from slow_road import FAR_ADDRESS

RULES = Path(__file__).parent / "documents" / "seaview.md"


async def my_bookings(email: str) -> list:
    """The bookings of a guest: day and room."""
    with connect(FAR_ADDRESS) as db:  # new, and it blocks
        found = db.execute(
            "SELECT b.* FROM bookings b JOIN guests g"
            " ON g.id = b.guest WHERE g.email = %s"
            " ORDER BY b.arrive",
            [email],
        ).fetchall()
        lines = []
        for booking in found:  # one more query for each line
            room = db.execute(
                "SELECT name FROM room_types WHERE id = %s",
                [booking["room_type"]],
            ).fetchone()
            lines.append([str(booking["arrive"]), room["name"]])
        return lines


async def look_up(node_input: str) -> str:
    """Finds the section. The waiting plays the embedding."""
    await asyncio.sleep(0.4)
    parts = RULES.read_text().split("\n## ")
    return next(p for p in parts if p.startswith("Pets"))


def with_reader(search):
    """The search, and then a second agent reads the section."""
    robot = Robot(turns=[(4.5, 0, "Up to 10 kg, Rs 800")])
    reader = Agent(name="reader", model=robot)
    return Workflow(
        name="answering",
        description="Answers questions about the hotel.",
        input_schema=str,
        edges=[("START", search, reader)],
    )
