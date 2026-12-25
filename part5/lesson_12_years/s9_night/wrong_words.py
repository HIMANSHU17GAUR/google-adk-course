"""Another bad night: StayDesk answers fast, and it is wrong.

python wrong_words.py    switch it off, then: who read it?
"""

import logging
import os
import sqlite3
import sys
import tempfile
from textwrap import wrap

BOX = tempfile.mkdtemp()
MEERA = ("Meera", "only-for-this-demo")
os.environ |= {
    "STAGE": "laptop",
    "DESK_PASSWORD": MEERA[1],
    "GOOGLE_API_KEY": "not-a-key",
    "GOOGLE_GEMINI_BASE_URL": "http://127.0.0.1:9",  # nobody
    "CHATS_DB": f"sqlite+aiosqlite:///{BOX}/chats.db",
    "STAYDESK_DB": f"{BOX}/staydesk.db",
    "LIBRARY_DB": f"{BOX}/library.db",
}
sys.path[:0] = ["../final", "../final/tests"]

from app import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from google.adk.models import Gemini, LlmResponse  # noqa: E402
from google.genai.types import ModelContent  # noqa: E402
from robot import say  # noqa: E402

RULE = "What is the cancellation rule at Seaview?"
WRONG = "You can always cancel for free."
GUESTS = [RULE, "Hello!", RULE, "Is there a pool?", RULE]
WHO_READ_IT = """
    SELECT COUNT(DISTINCT session_id) FROM events
    WHERE event_data ->> 'author' <> 'user'
      AND event_data LIKE '%always cancel for free%'"""
calls = []


async def stand_in(self, request, stream=False):
    """Plays Gemini. About cancelling, it is always wrong."""
    said = request.contents[-1].parts[-1].text
    calls.append(said)
    words = WRONG if "cancel" in said else "How can I help?"
    yield LlmResponse(content=ModelContent(words))


def new_guest(page, text):
    page.cookies.clear()
    page.get("/")
    return say(page, text)[-1]["text"]


def show(who, text):
    for line in wrap(text, 52):
        print(f"{who:<10}{line}")
        who = ""


def night():
    with TestClient(app) as page:
        first = [new_guest(page, text) for text in GUESTS]
        show("guest", RULE)
        show("StayDesk", first[0])
        before = len(calls)
        answer = page.post("/switch/off", auth=MEERA).json()
        show("Meera", f"/switch/off  ->  {answer['staydesk']}")
        show("guest", RULE)
        show("StayDesk", new_guest(page, RULE))
    print("model calls since the switch:", len(calls) - before)
    with sqlite3.connect(f"{BOX}/chats.db") as db:
        [found] = db.execute(WHO_READ_IT).fetchone()
        [chats] = db.execute(
            "SELECT COUNT(*) FROM sessions"
        ).fetchone()
    print(f"chats with the wrong words: {found} of {chats}")
    return found, chats, len(calls) - before


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    Gemini.generate_content_async = stand_in  # for every agent
    print("stand-in model; the final StayDesk of this course")
    night()
