"""A travel desk with two tools: weather and currency."""
from google.adk.agents import Agent

WEATHER = {"tokyo": (8, "clear"), "paris": (6, "rainy"),
           "dubai": (27, "sunny"), "delhi": (17, "hazy")}
RATES_TO_INR = {"INR": 1.0, "JPY": 0.57, "EUR": 97.0,
                "AED": 24.5, "USD": 89.0}  # example rates


def get_weather(city: str) -> dict:
    """Get today's weather for a city.

    Args:
        city: City name, for example "Tokyo".
    """
    found = WEATHER.get(city.strip().lower())
    if not found:
        return {"status": "error",
                "message": f"No weather data for {city}."}
    temp, sky = found
    return {"status": "ok", "city": city,
            "temp_c": temp, "sky": sky}


def convert_currency(amount: float, from_code: str,
                     to_code: str) -> dict:
    """Convert money from one currency to another.

    Args:
        amount: How much money, for example 20000.
        from_code: Currency code to convert from, e.g. "INR".
        to_code: Currency code to convert to, e.g. "JPY".
    """
    a, b = from_code.upper(), to_code.upper()
    if a not in RATES_TO_INR or b not in RATES_TO_INR:
        return {"status": "error",
                "message": "Unknown currency code."}
    value = amount * RATES_TO_INR[a] / RATES_TO_INR[b]
    return {"status": "ok", "amount": round(value, 2),
            "currency": b}


root_agent = Agent(
    name="travel_desk",
    model="gemini-3.5-flash",
    instruction=(
        "You help travellers. Use get_weather for weather "
        "and convert_currency for money. Never invent "
        "numbers. Keep answers short."
    ),
    tools=[get_weather, convert_currency],
)
