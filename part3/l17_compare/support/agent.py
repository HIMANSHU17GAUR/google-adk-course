"""Support agent: model and thinking level come from env."""
import os

from google.adk import Agent
from google.genai import types

from .guards import guard_refund
from .store import (get_order, help_article, refund,
                    track_parcel)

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
Answer in two or three short sentences."""

MODEL = os.environ.get("SUPPORT_MODEL", "gemini-3.5-flash")
THINKING = os.environ.get("SUPPORT_THINKING")  # low, high
CONFIG = types.GenerateContentConfig(
    thinking_config=types.ThinkingConfig(
        thinking_level=THINKING)) if THINKING else None

root_agent = Agent(
    name="support",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[get_order, track_parcel, refund, help_article],
    before_tool_callback=guard_refund,
    generate_content_config=CONFIG,
)
