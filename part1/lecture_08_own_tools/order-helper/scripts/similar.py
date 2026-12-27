"""Five tools that do the same. Which one does the model take?"""

import asyncio
from collections import Counter

from google.adk.agents import Agent

from scripts.helper import ask


def get_order(order_id: str) -> dict:
    """Gets an order."""
    return {"status": "on the way"}

def get_order_info(order_id: str) -> dict:
    """Gets information about an order."""
    return {"status": "on the way"}

def fetch_order_details(order_id: str) -> dict:
    """Fetches the details of an order."""
    return {"status": "on the way"}

def order_status_v2(order_id: str) -> dict:
    """The status of an order (new)."""
    return {"status": "on the way"}

def track_order(order_id: str) -> dict:
    """Tracks an order."""
    return {"status": "on the way"}

SAME = [get_order, get_order_info, fetch_order_details, order_status_v2, track_order]
QUESTIONS = ["Where is A-1043?", "What about my order A-1043?", "Tell me something about A-1043.",
             "Is A-1043 coming today?", "Any news about A-1043?", "Status of A-1043, please."]


async def main():
    agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=SAME,
                  instruction="You help customers of a shop. Max 15 words.")
    results = await asyncio.gather(*[ask(agent, question) for question in QUESTIONS])
    taken = Counter(call for result in results for call, _ in result.calls)
    print("taken:     ", dict(taken))
    print("never used:", [tool.__name__ for tool in SAME if tool.__name__ not in taken])


asyncio.run(main())
