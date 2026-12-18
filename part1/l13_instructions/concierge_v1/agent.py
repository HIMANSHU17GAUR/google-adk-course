"""A hotel concierge with a one-line instruction."""
from google.adk.agents import Agent

root_agent = Agent(
    name="concierge_v1",
    model="gemini-3.5-flash",
    instruction="You are a hotel concierge.",
)
