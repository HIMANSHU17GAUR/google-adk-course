"""Three steps, one after the other."""

import os
from pathlib import Path

from google.adk.agents import Agent
from google.adk.apps import App, ResumabilityConfig


def check_stock(product: str) -> dict:
    """Step 1: checks whether we have the product."""
    print("   >>> check_stock runs")
    return {"product": product, "in_stock": True}


def take_payment(product: str) -> dict:
    """Step 2: takes the money. Use it after check_stock."""
    print("   >>> take_payment runs")
    return {"paid": True, "amount": "49 EUR"}


def book_truck(product: str) -> dict:
    """Step 3: books the truck. Use it after take_payment."""
    if Path("power_off").exists():
        print("   >>> POWER FAILURE", flush=True)
        os._exit(1)  # the computer is off, right now
    print("   >>> book_truck runs")
    return {"truck": "booked", "day": "Tuesday"}


root_agent = Agent(
    name="order_agent",
    model="gemini-3.8-flash",
    instruction=(
        "You handle orders. Do these steps, one after the other, never two at "
        "once: check_stock, take_payment, book_truck. Then confirm the order."
    ),
    tools=[check_stock, take_payment, book_truck],
)

app = App(
    name="order_agent",
    root_agent=root_agent,
    resumability_config=ResumabilityConfig(is_resumable=True),
)
