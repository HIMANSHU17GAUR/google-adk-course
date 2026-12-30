"""Nobody asks this agent anything. It wakes up when Red Fox sends news about a parcel."""

from google.adk import Agent

from .letters import find_customer, write_to_customer

INSTRUCTION = """You work for a small lamp shop, the Little Lamp. You get news about parcels, as JSON. No person reads your answer.
    First find the customer of the parcel. Then write one short and friendly letter to the customer: what has happened, and what comes next.
    If something is broken, promise nothing. Say that Nils from the shop will call them today.
    At the end, say in one short sentence what you did."""

root_agent = Agent(
    name="parcel_news",
    model="gemini-3.5-flash-lite",
    instruction=INSTRUCTION,
    tools=[find_customer, write_to_customer],
)
