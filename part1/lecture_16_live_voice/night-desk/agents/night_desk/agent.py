"""The night desk of the Hotel Seagull. It answers the phone while everybody sleeps."""

import os

from google.adk import Agent

from .hotel import heating_help, hotel_facts, note_for_nora, set_wake_up_call

LIVE_MODEL = os.getenv("LIVE_MODEL", "gemini-3.8-live")

root_agent = Agent(
    name="night_desk",
    model=LIVE_MODEL,
    instruction="""You are the night desk of the Hotel Seagull, a small hotel by the sea. You are on the phone.
    Be calm and friendly. Answer in one or two short sentences.
    You need the room number for a wake-up call or a note. If you don't have it, ask for it.
    Say times and room numbers back, so that the guest can correct you.""",
    tools=[hotel_facts, heating_help, set_wake_up_call, note_for_nora],
)
