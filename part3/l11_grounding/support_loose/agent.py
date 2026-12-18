"""The same agent with a loose instruction: no grounding rules."""
from google.adk import Agent

from .guards import guard_refund
from .store import (get_order, help_article, refund,
                    track_parcel)

MODEL = "gemini-3.5-flash"

INSTRUCTION = """\
You are the friendly support assistant of an online store.
Help customers with their orders, refunds and questions.
Be helpful and reassuring.
Answer in two or three short sentences."""

root_agent = Agent(
    name="support_loose",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[get_order, track_parcel, refund, help_article],
    before_tool_callback=guard_refund,
)
