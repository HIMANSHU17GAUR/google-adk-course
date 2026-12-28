"""Leo suggests 80 euros. Grace is the manager. She says yes, but to another amount."""

import asyncio

from google.adk.agents import Agent

from hotel.discount import say_sorry_with_money
from scripts.helper import Chat

agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[say_sorry_with_money],
              instruction="You help Leo at the front desk of a hotel. Tell him what was really paid. One sentence.")


async def main():
    for title, response in (
            ("Grace approves 50", {"confirmed": True, "payload": {"euros": 50, "approved_by": "grace"}}),
            ("Leo approves it himself", {"confirmed": True, "payload": {"euros": 80, "approved_by": "leo"}}),
            ("Grace says no", {"confirmed": False})):
        chat = Chat(agent)
        result = await chat.say("The heating in room 5 was broken for two nights. 80 euros back for B-102, please.")
        call = result.waiting[0]
        print(f"\nGrace reads: {call.args['toolConfirmation']['hint']}")
        print(f"{title}: {response}")
        result = await chat.reply(call, response)
        print(f"tool:  {result.answers[-1] if result.answers else '-'}")
        print(f"agent: {result.text.strip()}")


asyncio.run(main())
