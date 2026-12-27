"""The customer forgets the city. Does the agent ask, or does it guess?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask


def with_default(order_id: str, street: str, city: str = "") -> dict:
    """Changes the delivery address of an order."""
    return {"done": True}

def with_must(order_id: str, street: str, city: str) -> dict:
    """Changes the delivery address of an order."""
    return {"done": True}

def with_sentence(order_id: str, street: str, city: str) -> dict:
    """Changes the delivery address of an order.

    Only call this when the customer has written the city. If not, ask for it. Never guess it.
    """
    return {"done": True}


async def main():
    for tool in (with_default, with_must, with_sentence):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="You help customers of a shop. Max 15 words.")
        print(tool.__name__)
        for _ in range(3):
            result = await ask(agent, "I have moved. Please send A-1044 to 7 Hill Street.")
            inputs = {k: v for _, args in result.calls for k, v in args.items() if k != "order_id"}
            print("  ", inputs or "asks back", "|", " ".join(result.text.split())[:70])


asyncio.run(main())
