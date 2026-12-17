"""Tools that use state, report errors and ask first."""
from google.adk.agents import Agent
from google.adk.tools import FunctionTool, ToolContext

PRICES = {"goa": 4500, "jaipur": 3800, "shimla": 5200}


def get_hotel_price(city: str) -> dict:
    """Get the price of one hotel night in a city.

    Args:
        city: City name, for example "Goa".
    """
    price = PRICES.get(city.strip().lower())
    if price is None:
        return {"status": "error",
                "message": f"No hotels in {city}. "
                           "Try Goa, Jaipur or Shimla."}
    return {"status": "ok", "city": city,
            "price_per_night": price, "currency": "INR"}


def book_hotel(city: str, nights: int,
               tool_context: ToolContext) -> dict:
    """Book a hotel. This spends the guest's money.

    Args:
        city: City name, for example "Goa".
        nights: Number of nights, for example 2.
    """
    price = PRICES.get(city.strip().lower())
    if price is None:
        return {"status": "error", "message": "Unknown city."}
    booking = {"city": city, "nights": nights,
               "total_inr": price * nights}
    tool_context.state["last_booking"] = booking
    return {"status": "booked", **booking}


root_agent = Agent(
    name="trip_booker",
    model="gemini-2.5-flash",
    instruction=(
        "You book hotels. First check the price with "
        "get_hotel_price and tell the total. Then call "
        "book_hotel at once: the app shows the guest an "
        "Approve button, so do not ask in chat. If a tool "
        "returns an error, explain it kindly."
    ),
    tools=[get_hotel_price,
           FunctionTool(book_hotel,
                        require_confirmation=True)],
)
