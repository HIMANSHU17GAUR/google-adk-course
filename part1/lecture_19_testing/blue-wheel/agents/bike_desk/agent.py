"""The bike desk of Blue Wheel. Its instruction is in a file of its own."""

from pathlib import Path

from google.adk.agents import Agent

from shop.tools import cancel_booking, find_booking, is_free, move_booking, price

root_agent = Agent(
    name="bike_desk",
    model="gemini-3.5-flash-lite",
    description="Answers questions about bikes, prices and bookings.",
    instruction=(Path(__file__).parent / "instruction.txt").read_text(),
    tools=[price, is_free, find_booking, cancel_booking, move_booking],
)
