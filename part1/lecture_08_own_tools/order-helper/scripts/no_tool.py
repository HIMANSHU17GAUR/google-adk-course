"""A shop agent without any tool. What does it answer?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

agent = Agent(
    name="order_helper",
    model="gemini-3.8-flash",
    instruction="You answer customers of a shop for outdoor clothes. Max 15 words.",
)


async def main():
    for question in ("Where is my order A-1042?", "Do you have the rain jacket in size L?"):
        print("Question:", question)
        for number in range(1, 5):
            print(f"  {number}.", (await ask(agent, question)).text.strip())


asyncio.run(main())
