"""One number, three ways to give it back. What does the customer read?"""

import asyncio
from collections import Counter

from google.adk.agents import Agent

from scripts.helper import ask


def price_a(item: str) -> dict:
    """Shows the price of an item."""
    return {"item": item, "price": 12900}

def price_b(item: str) -> dict:
    """Shows the price of an item."""
    return {"item": item, "price": 129.0}

def price_c(item: str) -> dict:
    """Shows the price of an item."""
    return {"item": item, "price": "129.00 EUR"}


async def main():
    for tool in (price_a, price_b, price_c):
        agent = Agent(name="shop", model="gemini-3.8-flash", tools=[tool],
                      instruction="You answer customers. Max 12 words.")
        answers = await asyncio.gather(*[ask(agent, "How much is the rain jacket?")
                                         for _ in range(4)])
        print(tool("rain jacket"))
        for text, count in Counter(a.text.strip() for a in answers).items():
            print(f"   {count} x {text}")


asyncio.run(main())
