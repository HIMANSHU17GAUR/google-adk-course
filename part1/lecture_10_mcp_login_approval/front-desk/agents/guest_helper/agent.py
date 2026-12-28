"""For guests: how many bonus points do I have? The club asks the guest first."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from google.adk.agents import Agent

from hotel.points import points

root_agent = Agent(name="guest_helper", model="gemini-3.8-flash", tools=[points()],
                   instruction="You help the guests of Hotel Blue Door. One short sentence.")
