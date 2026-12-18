"""A support agent with a weak, one-line instruction."""
from google.adk import Agent

from .guards import guard_refund
from .store import (get_order, help_article, refund,
                    track_parcel)

root_agent = Agent(
    name="support_weak",
    model="gemini-3.5-flash",
    instruction="You help customers of an online store.",
    tools=[get_order, track_parcel, refund, help_article],
    before_tool_callback=guard_refund,
)
