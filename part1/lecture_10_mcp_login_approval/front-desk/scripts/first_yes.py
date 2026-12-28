"""The agent wants to cancel a booking. It stops, and it waits for a person."""

import asyncio

from google.adk.agents import Agent

from hotel.risky import cancel, find
from hotel.tools import bookings
from scripts.helper import Chat, names

agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[bookings(["find_bookings"]), cancel],
              instruction="You help Leo at the front desk of a hotel. One short sentence.")


async def main():
    for confirmed in (False, True):
        chat = Chat(agent)
        result = await chat.say("Yuki Mori is ill. Please cancel the booking.")
        print(f"\nmodel:   {names(result.calls)}")
        print(f"agent:   {result.text.strip() or '(no text)'}")
        for call in result.waiting:
            print(f"waiting: {call.name}\n         {call.args['toolConfirmation']}")
            print(f"         {call.args['originalFunctionCall']['name']} {call.args['originalFunctionCall']['args']}")
            result = await chat.reply(call, {"confirmed": confirmed})
            print(f"Leo:     {'Approve' if confirmed else 'Reject'}")
        print(f"agent:   {result.text.strip()}")
        print(f"system:  {find('B-103')['status']}")


if __name__ == "__main__":
    asyncio.run(main())
