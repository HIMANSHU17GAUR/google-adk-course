"""Our agent becomes a tool for others: Claude Code, a code editor, or another agent."""

import logging

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import to_mcp_server

from hotel.tools import bookings

logging.disable(logging.CRITICAL)
rooms = Agent(name="hotel_rooms", model="gemini-3.8-flash", tools=[bookings(["list_rooms", "find_bookings"])],
              description="Knows the rooms and the free nights of Hotel Blue Door.",
              instruction="Answer questions about rooms of Hotel Blue Door. One short sentence. No names of guests.")

if __name__ == "__main__":
    to_mcp_server(rooms).run()
