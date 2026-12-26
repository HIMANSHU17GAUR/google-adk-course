from google.adk.agents import Agent


def get_opening_hours(day: str) -> dict:
    """Returns the opening hours of the shop for one day of the week."""
    return {"status": "success", "day": day, "open": "closed" if day.lower() == "sunday" else "from 9 to 18 o'clock"}


root_agent = Agent(
    name="voice_agent",
    model="gemini-3.8-live",
    description="Answers the phone of the shop.",
    instruction="You answer the phone of a shop. Use get_opening_hours for questions about opening hours. Answer in one short sentence.",
    tools=[get_opening_hours],
)
