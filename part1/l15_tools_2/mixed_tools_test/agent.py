"""Test only: google_search next to a function tool."""
from google.adk.agents import Agent
from google.adk.tools import google_search

PRICES = {"goa": 4500, "jaipur": 3800, "shimla": 5200}


def get_hotel_price(city: str) -> dict:
    """Get the price of one hotel night in a city.

    Args:
        city: City name, for example "Goa".
    """
    price = PRICES.get(city.strip().lower())
    if price is None:
        return {"status": "error",
                "message": "No hotels there."}
    return {"status": "ok", "price_per_night": price}


root_agent = Agent(
    name="mixed_tools_test",
    model="gemini-3.5-flash",
    instruction="Use your tools.",
    tools=[google_search, get_hotel_price],
)
