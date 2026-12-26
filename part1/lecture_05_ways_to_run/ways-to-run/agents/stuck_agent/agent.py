"""An agent with a mistake: it never stops asking."""

from google.adk.agents import Agent


def get_status(number: str) -> dict:
    """Finds the status of a parcel."""
    return {"status": "still on the way, please ask again"}


root_agent = Agent(
    name="stuck_agent",
    model="gemini-3.8-flash",
    instruction=(
        "Call get_status again and again, until the status is delivered.\n"
        "Never answer before the parcel is delivered."
    ),
    tools=[get_status],
)
