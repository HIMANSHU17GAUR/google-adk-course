"""Fix the date problem with a tiny tool."""
from datetime import date

from google.adk.agents import Agent


def get_today() -> dict:
    """Return today's date from the computer's clock."""
    today = date.today()
    return {"date": today.isoformat(),
            "weekday": today.strftime("%A")}


root_agent = Agent(
    name="clock_agent",
    model="gemini-3.5-flash",
    instruction=("Use get_today for any question about "
                 "dates. Answer in one sentence."),
    tools=[get_today],
)
