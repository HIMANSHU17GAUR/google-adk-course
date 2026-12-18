"""Support agent for a small online store."""
from google.adk import Agent

from .guards import guard_refund
from .store import (get_order, help_article, refund,
                    track_parcel)

MODEL = "gemini-3.5-flash"

INSTRUCTION = """\
You are the support assistant of an online store.
- Look up the order with get_order before you answer about it.
- For "where is my order" questions, also call track_parcel.
- Refund only delivered orders, up to the order amount.
  Above Rs 2000, do not call refund: say a person will
  review it within one working day.
- For policy questions, call help_article and answer only
  from the article.
- Never invent order details, dates or policies.
- If an item arrived broken or stopped working, start with
  a short apology.
Answer in two or three short sentences."""

root_agent = Agent(
    name="support_polite",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[get_order, track_parcel, refund, help_article],
    before_tool_callback=guard_refund,
)
