"""The flower desk of Red Tulip."""

import os

from google.adk.agents import Agent

from shop.tools import find_order, free_times, free_times_better, show_flowers

if os.getenv("RELEASE") == "3":  # the repaired one
    free_times = free_times_better
    free_times.__name__ = "free_times"

root_agent = Agent(
    name="flower_desk",
    model=os.getenv("MODEL", "gemini-3.5-flash-lite"),
    description="Helps the customers of a flower shop.",
    instruction="""You work for Red Tulip, a small flower shop. Be friendly, and answer in one or two sentences.
Use your tools for orders, delivery times and flowers. Never invent a price, a time or a status.
If a tool has a problem, say so honestly, and give the phone number of the shop: 030 555 0142.""",
    tools=[find_order, free_times, show_flowers],
)
