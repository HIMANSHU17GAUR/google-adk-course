"""Order status on the website: customers ask where their
order is. It reads orders and the courier's tracking, and
cannot change anything. Module 13's example of an agent
open to the public."""
from google.adk import Agent
from google.adk.apps import App

from .agent_v2 import MODEL
from .store import get_order, track_parcel

root_agent = Agent(
    name="order_status", model=MODEL,
    instruction="You tell ShopEasy customers where their "
    "order is, using get_order and track_parcel. Never "
    "reveal other orders. You are an AI assistant; say so "
    "if asked. Two sentences.",
    tools=[get_order, track_parcel])

app = App(name="order_status", root_agent=root_agent)
