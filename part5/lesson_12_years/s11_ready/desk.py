"""Starts, kills and visits the server for our proofs."""

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

FOLDER = Path(sys.argv[1] if len(sys.argv) > 1 else "../final")
NEW = (FOLDER / "chats.py").exists()  # a database address
BOX = Path(tempfile.mkdtemp())
LOG = BOX / "server.log"
HOTEL = str(BOX / "staydesk.db")
PASSWORD = "only-for-this-demo"
os.environ |= {
    "STAGE": "laptop",
    "DESK_PASSWORD": PASSWORD,
    "GOOGLE_API_KEY": "not-a-key",
    "GOOGLE_GEMINI_BASE_URL": "http://127.0.0.1:9",  # nobody
    "CHATS_DB": "sqlite+aiosqlite:///" * NEW + f"{BOX}/chats.db",
    "STAYDESK_DB": HOTEL,
    "LIBRARY_DB": f"{BOX}/library.db",
}


def new_guest():
    """A browser. This guest waits 10 seconds, not longer."""
    home = "http://127.0.0.1:56480"
    page = httpx.Client(base_url=home, timeout=10)
    page.get("/").raise_for_status()  # brings the cookie
    return page


def start():
    """Comes back when the server answers."""
    global server
    with LOG.open("a") as log:
        server = subprocess.Popen(
            [sys.executable, "server.py", str(FOLDER)],
            stdout=log,
            stderr=log,
        )
    while server.poll() is None:
        try:
            return new_guest()
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("The server did not start: " + str(LOG))


def kill():
    """kill -9: the server cannot say goodbye."""
    server.kill()
    server.wait()

