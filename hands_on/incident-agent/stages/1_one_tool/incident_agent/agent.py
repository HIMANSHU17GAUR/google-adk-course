from google.adk.agents import Agent

from .read_tools import find_errors

root_agent = Agent(
    name="incident_manager",
    model="gemini-3.5-flash",
    instruction="You find out why a service of our company is broken.",
    tools=[find_errors],
)
