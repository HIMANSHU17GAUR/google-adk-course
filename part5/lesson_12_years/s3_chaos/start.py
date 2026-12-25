"""Opens one StayDesk, old or new, inside this process: with
empty databases, a stand-in model, and no way to the internet.
The folder of StayDesk is the first word of the command.
"""

import logging
import os
import sys
import tempfile
from datetime import datetime

BOX = tempfile.mkdtemp()
HOTEL = f"{BOX}/staydesk.db"
PASSWORD = "only-for-this-demo"
os.environ |= {
    "STAGE": "laptop",
    "DESK_PASSWORD": PASSWORD,
    "GOOGLE_API_KEY": "not-a-key",
    "GOOGLE_GEMINI_BASE_URL": "http://127.0.0.1:9",  # nobody
    "CHATS_DB": "memory",
    "STAYDESK_DB": HOTEL,
    "LIBRARY_DB": f"{BOX}/library.db",
}
sys.path.insert(0, sys.argv[1])

import httpx  # noqa: E402
from app import app  # noqa: E402
from robot import broken, meaning, play  # noqa: E402
from staydesk import handover, library  # noqa: E402

logging.disable(logging.CRITICAL)
play()
library.embed = meaning
library.build()
handover.now = lambda: datetime(2027, 1, 5, 10)  # ten o'clock


def browser():
    """A guest with a browser. It talks to the real app."""
    door = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=door, base_url="http://me")


def break_parts(*parts):
    """Only these parts are ill now."""
    broken.clear()
    broken.update(parts)
    ill = "database" in parts
    os.environ["STAYDESK_DB"] = "/gone/hotel.db" if ill else HOTEL
