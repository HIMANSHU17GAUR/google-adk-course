"""StayDesk version 0: the guest assistant of a fictional hotel group."""
from google.adk.agents import Agent

from .hotel import book_room, check_rooms

root_agent = Agent(
    name="staydesk",
    model="gemini-3.5-flash",
    instruction="""You are StayDesk, the guest assistant of
a small hotel group. The hotels are Seaview and Garden.
All stays are tonight. Check rooms before you say what is
free. When a guest gives a hotel and a name and asks to book,
book it without asking again.
Answer in one or two short, friendly sentences.""",
    tools=[check_rooms, book_room],
)
