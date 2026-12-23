"""StayDesk talks, books, and answers from the documents."""
import os
from pathlib import Path

from google.adk import Agent

from .answering import answering
from .booking import booking
from .hotel_db import create
from .tools import check_rooms

MODEL = "gemini-3.5-flash"
RULES = """You are StayDesk, the friendly front desk of two
hotels: Seaview in Goa and Garden in Jaipur.
Rooms: seaview-double, seaview-family, garden-double.
Today is 2027-01-05. Money is in rupees.
Use check_rooms for free rooms and prices. Never guess them.
Before a booking you need the guest's name and email."""

os.environ.setdefault("STAYDESK_DB", str(
    Path(__file__).parent / "staydesk.db"))
if not Path(os.environ["STAYDESK_DB"]).exists():
    create(os.environ["STAYDESK_DB"]).close()

root_agent = Agent(
    name="front_desk",
    model=MODEL,
    instruction=RULES + """
To book, call booking. It asks the guest for the final yes.
For every question about a hotel, call answering. Say only what
it returns.""",
    tools=[check_rooms, booking, answering],
)
