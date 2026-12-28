"""The page shows a button. But Leo does not press it. He types: yes. What happens?"""

import asyncio

from google.adk.agents import Agent

from hotel.risky import cancel, find
from hotel.tools import bookings
from scripts.helper import Chat, names

agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[bookings(["find_bookings"]), cancel],
              instruction="You help Leo at the front desk of a hotel. One short sentence.")


async def main():
    chat = Chat(agent)
    first = await chat.say("Yuki Mori is ill. Please cancel the booking.")
    print("1. waiting:", names(first.waiting), "| status:", find("B-103")["status"])
    second = await chat.say("yes")
    print("2. Leo types yes. model:", names(second.calls), "| agent:", second.text.strip()[:100])
    print("   waiting:", names(second.waiting), "| status:", find("B-103")["status"])
    for call in first.waiting[:1]:
        third = await chat.reply(call, {"confirmed": True})
        print("3. Leo presses the first button. agent:", third.text.strip()[:100], "| status:", find("B-103")["status"])
    for call in second.waiting[:1]:
        fourth = await chat.reply(call, {"confirmed": True})
        print("4. Leo presses the second button. agent:", fourth.text.strip()[:100], "| status:", find("B-103")["status"])


asyncio.run(main())
