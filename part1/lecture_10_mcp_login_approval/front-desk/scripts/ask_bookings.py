"""An agent works with the booking system. Three tools are enough, five are too many."""

import asyncio

from google.adk.agents import Agent

from hotel.tools import bookings
from scripts.helper import Chat

agent = Agent(
    name="front_desk", model="gemini-3.8-flash",
    tools=[bookings(["list_rooms", "find_bookings", "create_booking"])],
    instruction="You help Leo at the front desk of Hotel Blue Door. Today is 2026-12-27. Max 30 words.")


async def main():
    chat = Chat(agent)
    for question in ("When does Ines Costa come, and what does she pay for the whole stay?",
                     "Please book room 3 for Tim Berg, from 5 January, two nights.",
                     "Room 9 for Lara Nowak tomorrow, one night, please."):
        result = await chat.say(question)
        print(f"\nLeo:   {question}")
        for call in result.calls:
            print(f"model: {call.name} {dict(call.args)}")
        print(f"agent: {result.text.strip()}")


asyncio.run(main())
