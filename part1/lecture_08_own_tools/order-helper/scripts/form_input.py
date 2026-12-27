"""One order with several items. The input is a list of small forms."""

import asyncio
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import ask


class Item(BaseModel):
    name: str = Field(description="The product, for example rain jacket")
    size: Literal["S", "M", "L", "-"] = Field("-", description="Minus, if it has no size")
    pieces: int = Field(1, ge=1, le=10)


def place_order(items: list[Item], gift: bool = False, card_text: str = "") -> dict:
    """Puts one order into the system. Use one call for the whole order.

    Args:
        items: All products of the order.
        gift: True, if it is a present.
        card_text: The words for the card. Only for a present.
    """
    for item in items:
        print("  ", type(item).__name__, item)
    print("   gift:", gift, "| card:", card_text)
    return {"done": True, "pieces": sum(item.pieces for item in items)}


agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[place_order],
              instruction="You take orders for a shop. Max 25 words.")

if __name__ == "__main__":
    result = asyncio.run(ask(
        agent, "Hi! My two boys go camping. I need two rain jackets in S, one lamp, and for my wife a "
               "backpack. It's her birthday, so please write: Happy birthday, Lena!"))
    print(result.text.strip())
