"""Hands a guest over to a person, and stays quiet meanwhile."""
import os
import re
from datetime import datetime
from typing import Literal
from zoneinfo import ZoneInfo

from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import ToolContext
from google.genai import types

from .hotel_db import connect

Reason = Literal["wants_a_person", "complaint", "money",
                 "not_in_documents", "special_wish"]
OPEN, CLOSE = 8, 22                  # the hours of our people


def now():
    return datetime.now(ZoneInfo("Asia/Kolkata"))


def promise(hour):
    """What we can really promise at this time of the day."""
    if OPEN <= hour < CLOSE:
        return "A person will answer here within 15 minutes."
    return f"Our people are back at {OPEN} in the morning."


def last_lines(session, count=6):
    """The real words of the chat, not a summary."""
    lines = []
    for event in session.events:
        for part in (event.content and event.content.parts) or []:
            if part.text and not part.thought:
                lines.append(f"{event.author}: {part.text.strip()}")
    return "\n".join(lines[-count:])


def open_ticket(session_id):
    db = connect(os.environ["STAYDESK_DB"])
    row = db.execute(
        "SELECT * FROM tickets WHERE session = ?"
        " AND closed IS NULL", (session_id,)).fetchone()
    db.close()
    return row


def write_ticket(session, reason, wish):
    """One open ticket for one chat. It always has the last words."""
    db = connect(os.environ["STAYDESK_DB"])
    db.execute(
        "INSERT INTO tickets (session, reason, wish, chat, opened)"
        " VALUES (?,?,?,?,?)"
        " ON CONFLICT (session) WHERE closed IS NULL DO UPDATE SET"
        " reason = excluded.reason, wish = excluded.wish,"
        " chat = excluded.chat",
        (session.id, reason, wish, last_lines(session),
         now().isoformat(timespec="minutes")))
    db.close()
    return open_ticket(session.id)


def hand_over(reason: Reason, wish: str,
              tool_context: ToolContext) -> dict:
    """Give this chat to a person at the hotel.

    Use it when the guest asks for a person, complains, has a
    question about a payment or a refund, has lost something, or
    has a special wish that no other tool can do. Do not use it
    for prices, bookings, or questions about the hotel.

    wish: what the guest needs, in one sentence
    """
    ticket = write_ticket(tool_context.session, reason, wish)
    return {"ticket": ticket["id"], "say": promise(now().hour)}


DANGER = re.compile(r"\b(fire|ambulance|unconscious|bleeding|"
                    r"not breathing|heart attack)\b", re.I)


def before_the_model(callback_context: CallbackContext):
    """Danger first. Then: is a person already in this chat?"""
    ctx = callback_context
    words = " ".join(p.text or "" for p in ctx.user_content.parts)
    if DANGER.search(words):
        write_ticket(ctx.session, "danger", words)
        return speak("Please call 112 now. Then dial 0 in your "
                     "room. I have also told our front desk.")
    if ticket := open_ticket(ctx.session.id):
        write_ticket(ctx.session, ticket["reason"], ticket["wish"])
        return speak("Our front desk can see your message.")
    return None                      # StayDesk answers


def speak(text):
    return types.Content(role="model",
                         parts=[types.Part(text=text)])


def close(ticket_id):
    """The person is finished. StayDesk may talk again."""
    db = connect(os.environ["STAYDESK_DB"])
    db.execute("UPDATE tickets SET closed = ? WHERE id = ?",
               (now().isoformat(timespec="minutes"), ticket_id))
    db.close()


def all_open():
    """The tickets for our people, the oldest one first."""
    db = connect(os.environ["STAYDESK_DB"])
    rows = db.execute("SELECT * FROM tickets WHERE closed IS NULL"
                      " ORDER BY id").fetchall()
    db.close()
    return rows
