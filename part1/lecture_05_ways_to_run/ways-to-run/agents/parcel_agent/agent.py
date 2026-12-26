from google.adk.agents import Agent

from .tools import get_parcel, open_ticket

root_agent = Agent(
    name="parcel_agent",
    model="gemini-3.8-flash",
    description="Answers questions about parcels.",
    instruction=(
        "You are the parcel service of a small online shop.\n"
        "Always look up the parcel with get_parcel. Never guess.\n"
        "If a parcel is lost or damaged, open a ticket.\n"
        "Answer in one or two short, friendly sentences.\n"
        "The language of the customer: {language?}"
    ),
    tools=[get_parcel, open_ticket],
)
