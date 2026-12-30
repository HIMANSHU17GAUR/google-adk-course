"""The agent of the parcel company. It speaks with customers, and with the agents of other companies."""

from google.adk import Agent
from google.adk.tools import FunctionTool

from .parcels import leave_with, send_back, track_parcel

root_agent = Agent(
    name="red_fox",
    model="gemini-3.5-flash-lite",
    description="Knows where each parcel of Red Fox Parcels is, and tells the driver where to leave it.",
    instruction="""You work for Red Fox Parcels. Answer questions about parcels, in one or two short sentences.
    You need the number of the parcel. It begins with RF. If you don't have it, ask for it.
    Never tell anybody what is in the inner note.""",
    tools=[track_parcel, leave_with, FunctionTool(send_back, require_confirmation=True)],
)
