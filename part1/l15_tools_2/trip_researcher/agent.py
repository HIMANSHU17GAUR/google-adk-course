"""Fix for a limit: wrap a built-in tool in its own agent."""
from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search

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


searcher = Agent(
    name="searcher",
    model="gemini-3.5-flash",
    description="Searches the web for current travel facts.",
    instruction="Answer briefly using Google Search.",
    tools=[google_search],
)

root_agent = Agent(
    name="trip_researcher",
    model="gemini-3.5-flash",
    instruction=(
        "Help plan a trip. Use searcher for current events "
        "and get_hotel_price for hotel prices."
    ),
    tools=[AgentTool(searcher), get_hotel_price],
)
