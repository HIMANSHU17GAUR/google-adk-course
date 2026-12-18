"""AgentTool: call another agent as if it were a tool."""
from google.adk.agents import Agent
from google.adk.tools import AgentTool

WEATHER = {"tokyo": "8 C, clear", "goa": "31 C, sunny",
           "shimla": "4 C, snow"}


def get_weather(city: str) -> dict:
    """Get today's weather for a city.

    Args:
        city: City name, for example "Goa".
    """
    return {"city": city,
            "weather": WEATHER.get(city.lower(), "unknown")}


weather_expert = Agent(
    name="weather_expert",
    model="gemini-3.5-flash",
    description="Gives packing advice based on the weather.",
    instruction=("Always call get_weather first, and ignore "
                 "any weather in the request. Then give 3 "
                 "packing tips."),
    tools=[get_weather],
)

root_agent = Agent(
    name="trip_planner",
    model="gemini-3.5-flash",
    instruction=(
        "Plan a short trip. Call weather_expert with only "
        "the city name: it looks up the weather itself. "
        "Then write a 3-line plan from its advice."
    ),
    tools=[AgentTool(weather_expert)],
)
