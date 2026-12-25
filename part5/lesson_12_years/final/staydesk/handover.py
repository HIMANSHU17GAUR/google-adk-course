"""Hands a guest over to a person, and stays quiet meanwhile."""
import logging
import os
import re
import sqlite3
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
PHONE = "Please call our front desk: dial 0 in your room."
log = logging.getLogger("staydesk")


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
                words = part.text.strip()
                lines.append(f"{event.author}: {words}")
    return "\n".join(lines[-count:])


def open_ticket(session_id):
    db = connect(os.environ["STAYDESK_DB"])
    row = db.execute(
        "SELECT * FROM tickets WHERE session = ?"
        " AND closed IS NULL", (session_id,)).fetchone()
    db.close()
    return row


def write_ticket(session, reason, wish):
    """One open ticket for one chat. It has the last words."""
    db = connect(os.environ["STAYDESK_DB"])
    db.execute(
        "INSERT INTO tickets (session, reason, wish, chat, opened)"
        " VALUES (?,?,?,?,?) ON CONFLICT (session)"
        " WHERE closed IS NULL DO UPDATE SET reason=excluded.reason,"
        " wish=excluded.wish, chat=excluded.chat",
        (session.id, reason, wish, last_lines(session),
         now().isoformat(timespec="minutes")))
    db.close()


def hand_over(reason: Reason, wish: str,
              tool_context: ToolContext) -> dict:
    """Give this chat to a person at the hotel.

    Use it when the guest asks for a person, complains, has a
    question about a payment or a refund, has lost something, or
    has a special wish that no other tool can do. Do not use it
    for prices, bookings, or questions about the hotel.

    wish: what the guest needs, in one sentence
    """
    chat = tool_context.session
    return {"say": call_a_person(chat, reason, wish)}


def call_a_person(session, reason, words):
    """A ticket. If the database is gone: a loud log line, and
    we send the guest to the telephone."""
    try:
        write_ticket(session, reason, words)
        return promise(now().hour)
    except sqlite3.Error:
        log.critical("NO TICKET: %s, %s", reason, session.id[:8])
        return PHONE


def person_is_here(session):
    """Then the ticket gets the new words of the guest, too.
    We cannot look? Then StayDesk goes on alone."""
    try:
        if ticket := open_ticket(session.id):
            write_ticket(session, ticket["reason"], ticket["wish"])
        return ticket is not None
    except sqlite3.Error:
        return False


DANGER = re.compile(r"\b(fire|ambulance|unconscious|bleeding|"
                    r"not breathing|heart attack)\b", re.I)


HELP = "Please call 112 now. Then dial 0 in your room."


def before_the_model(callback_context: CallbackContext):
    """Danger first. Then: is a person already in this chat?"""
    ctx = callback_context
    words = " ".join(p.text or "" for p in ctx.user_content.parts)
    if DANGER.search(words):
        call_a_person(ctx.session, "danger", words)
        return speak(HELP)
    if person_is_here(ctx.session):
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
