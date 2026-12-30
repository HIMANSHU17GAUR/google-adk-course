"""This agent doesn't only write text. It designs the screen, but only with our five parts."""

import json
from pathlib import Path

from a2ui.core import Catalog
from a2ui.inference_formats.direct_json import DirectJsonFormatFactory
from a2ui.processor import A2uiRequestProcessor
from google.adk import Agent

LAMPS = [
    {"name": "Moon", "color": "#f2e6b1", "euros": 39}, {"name": "Forest", "color": "#2e8b57", "euros": 59},
    {"name": "Harbour", "color": "#2f5d8a", "euros": 59}, {"name": "Strawberry", "color": "#d64550", "euros": 45},
]
parts = Catalog.from_json(json.loads((Path(__file__).parent / "parts.json").read_text()))
screen = A2uiRequestProcessor(catalogs=[parts], format_factory=DirectJsonFormatFactory())

def order_lamp(name: str) -> str:
    """Orders a lamp for the customer."""
    return f"Order 1003: one lamp {name}. It leaves the shop tomorrow."


root_agent = Agent(
    name="lamp_cards",
    model="gemini-3.8-flash",
    instruction=lambda context: f"""You show the lamps of a small shop. These are all our lamps: {json.dumps(LAMPS)}
    Take only lamps from this list, and the right prices. Show two or three lamps that fit, each one as a card:
    the lamp, its name, its price, and a button. Say one short sentence before the screen.
    If the customer orders a lamp: first call order_lamp, and wait for its answer. Only this tool knows the number of the order.
    Then show one card with this number.

    {screen.prompt_snippet}""",
    tools=[order_lamp],
)
