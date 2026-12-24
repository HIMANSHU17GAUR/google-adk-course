"""The other way: the final yes is only a sentence in a prompt."""

from google.adk import Agent
from staydesk.agent import MODEL, RULES
from staydesk.booking import booking
from staydesk.tools import book_room, check_rooms

THE_RULE = """
Always tell the guest the total price first, and wait for a
clear yes. Only then call book_room."""


def desk(tool, extra=""):
    return Agent(
        name="desk",
        model=MODEL,
        instruction=RULES + extra,
        tools=[check_rooms, tool],
    )


with_rule = desk(book_room, THE_RULE)
rule_lost = desk(book_room)  # somebody shortened the prompt
workflow = desk(booking)  # shortened too, but look
