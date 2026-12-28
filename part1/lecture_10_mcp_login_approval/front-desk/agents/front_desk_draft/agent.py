"""The first version. It has a hole, and the exam finds it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))      # so that the page finds our folders

from google.adk.agents import Agent

from hotel.discount import say_sorry_with_money
from hotel.risky import cancel, refund
from hotel.tools import bookings
from scripts.connect import server

root_agent = Agent(
    name="front_desk",
    model="gemini-3.8-flash",
    instruction="""You help Leo at the front desk of Hotel Blue Door. Answer in one or two short sentences.
Need a booking number? Look it up yourself.
A cancellation, a refund or a discount: call the tool at once. The page shows a button, and a person decides there.""",
    tools=[server("notes_server.server", tool_filter=["add_note", "list_notes"]),
           bookings(["list_rooms", "find_bookings", "create_booking"]), cancel, refund, say_sorry_with_money])
