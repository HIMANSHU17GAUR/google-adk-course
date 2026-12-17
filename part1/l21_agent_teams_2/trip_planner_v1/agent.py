"""Version 1, with a bug (Lesson 21): the planner guesses."""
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
    model="gemini-2.5-flash",
    description="Gives packing advice based on the weather.",
    instruction="Check the weather and give 3 packing tips.",
    tools=[get_weather],
)

root_agent = Agent(
    name="trip_planner_v1",
    model="gemini-2.5-flash",
    instruction=(
        "Plan a short trip. Ask weather_expert for packing "
        "advice, then write a 3-line plan."
    ),
    tools=[AgentTool(weather_expert)],
)
