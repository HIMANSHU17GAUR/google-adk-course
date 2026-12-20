"""A supplier's pricing agent, reached over A2A. In real life
it belongs to another company; here it runs on this laptop
so the lesson can watch both sides."""
from google.adk import Agent

from .agent_v2 import MODEL

PRICES = {"electric kettle": 1450, "microwave oven": 6100,
          "headphones": 790}


def get_quote(item: str, quantity: int) -> dict:
    """Wholesale price for a quantity of one item."""
    each = PRICES.get(item.strip().lower())
    if each is None:
        return {"error": f"we do not sell {item}"}
    return {"item": item, "quantity": quantity,
            "each": each, "total": each * quantity}


supplier = Agent(
    name="kettle_and_co_pricing",
    model=MODEL, tools=[get_quote],
    description="Wholesale prices from Kettle & Co.",
    instruction="You give wholesale quotes in rupees (Rs). "
    "Be brief.")
