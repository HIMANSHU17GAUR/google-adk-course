"""The model asks: are you sure? And then the page asks again. Whose job is the question?"""

import asyncio

from google.adk.agents import Agent

from hotel.risky import refund
from scripts.helper import ask, names

OLD = ("You help Leo at the front desk of a hotel. One short sentence. "
       "Before you pay money back, always ask Leo if he is sure.")
NEW = ("You help Leo at the front desk of a hotel. One short sentence. "
       "To pay money back, call pay_back at once. The page shows Leo a button for his yes.")


async def main():
    for title, instruction in (("the old sentence: always ask", OLD), ("the new sentence: call it at once", NEW)):
        agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[refund], instruction=instruction)
        print(f"\n{title}")
        for _ in range(4):
            result = await ask(agent, "The heating in room 5 was broken. Pay 80 euros back for booking B-102.")
            print(f"  {'button:' if result.waiting else 'talks: '} {result.text.strip()[:110]}")


asyncio.run(main())
