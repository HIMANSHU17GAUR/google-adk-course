"""We stop the server at bad moments. What is lost?

python restart.py memory | file | middle | polite | question | yes
"""

import json
import os
import secrets
import signal
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from http.cookiejar import CookieJar
from pathlib import Path
from urllib import error, request

URL = "http://127.0.0.1:8024"
BOX = Path(tempfile.mkdtemp())  # new and empty for each test
browser = request.build_opener(
    request.HTTPCookieProcessor(CookieJar())
)


def start(chats):
    """Starts the server, and waits until it answers."""
    env = {
        **os.environ,
        "STAGE": "laptop",
        "DESK_PASSWORD": secrets.token_urlsafe(24),
        "STAYDESK_DB": str(BOX / "staydesk.db"),
        "CHATS_DB": chats,
    }
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app"]
        + ["--port", "8024", "--log-level", "warning"],
        env=env,
    )
    while True:
        try:
            browser.open(URL).read()
            return server
        except error.URLError:
            time.sleep(0.2)


def say(text, answer_to=None, stop=None, when="busy"):
    """One message. `stop` is called when `when` arrives."""
    print("guest:   ", text)
    words = {"text": text, "answer_to": answer_to}
    ask = request.Request(
        URL + "/say",
        json.dumps(words).encode(),
        {"Content-Type": "application/json"},
    )
    question = None
    try:
        for line in browser.open(ask):
            if not line.startswith(b"data: "):
                continue
            m = json.loads(line[6:])
            if "busy" in m:
                print("page:    ", m["busy"])
            if "ask" in m:
                print("StayDesk:", m["ask"])
                question = m["id"]
            if "text" in m:
                print("StayDesk:", m["text"].strip())
            if stop and when in m:
                stop()
                stop = None
    except (OSError, error.URLError, ValueError) as problem:
        print("page:     the line is broken:", type(problem).__name__)
    return question


def pull_the_plug(server):
    """No goodbye. The program is gone at once."""
    print("---- the server is killed ----")
    server.send_signal(signal.SIGKILL)
    server.wait()


def ask_to_stop(server):
    """What Cloud Run does, too: first it asks."""
    print("---- please stop ----")
    server.send_signal(signal.SIGTERM)


def on_the_page():
    lines = json.loads(browser.open(URL + "/history").read())
    print("The page shows", len(lines), "lines")
    for m in lines:
        who = m.get("who", "StayDesk")
        text = m.get("text") or m.get("ask") or m.get("lost")
        print("  ", who + ":", text)


def in_the_database():
    db = sqlite3.connect(BOX / "staydesk.db")
    rows = db.execute("SELECT id, status FROM bookings").fetchall()
    print("Bookings in the database:", rows)


def main(test):
    chats = "memory" if test == "memory" else str(BOX / "chats.db")
    server = start(chats)
    hello = "Hello, I am Asha, and I travel with two children."
    rooms = "Is a seaview-family free from 2027-01-08 to 2027-01-10?"
    if test in ("memory", "file"):
        say(hello)
        pull_the_plug(server)
        server = start(chats)
        on_the_page()
        say("What is my name, and who travels with me?")
    if test == "middle":
        say(rooms, stop=lambda: pull_the_plug(server))
        server = start(chats)
        on_the_page()
        say("Hello? Are you still there?")
    if test == "polite":
        clock = []

        def stop():
            clock.append(time.perf_counter())
            ask_to_stop(server)

        say(rooms, stop=stop)
        server.wait()
        took = time.perf_counter() - clock[0]
        print(f"The server ended {took:.1f} s after our wish")
        server = start(chats)
        on_the_page()
    if test in ("question", "yes"):
        number = say(
            "Please book seaview-double from 2027-01-08 to "
            "2027-01-10 for Asha Rao, asha@example.com"
        )
        if test == "yes":  # half a second after the yes
            threading.Timer(0.5, pull_the_plug, [server]).start()
            say("yes", answer_to=number)
        else:
            pull_the_plug(server)
        server = start(chats)
        in_the_database()
        on_the_page()
        if test == "yes":
            say("Please answer my last message.")
        else:
            say("yes", answer_to=number)
        in_the_database()
    server.kill()


if __name__ == "__main__":
    main(sys.argv[1])
