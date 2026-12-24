"""Cloud Run asks first, and pulls the plug after 10 seconds.

python polite.py
No model. We play Cloud Run: SIGTERM 1.5 seconds after the
question, and SIGKILL 10 seconds later.
"""

import signal
import subprocess
import sys
import threading
import time
from http.client import IncompleteRead
from urllib import error, request

from slow_server import NOTES

URL = "http://127.0.0.1:55624"
WAIT = 10  # seconds that Cloud Run gives us


def start(limit):
    """A real uvicorn, with or without its own limit."""
    own = ["--timeout-graceful-shutdown", limit] if limit else []
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "slow_server:app"]
        + ["--port", "55624", "--log-level", "critical", *own]
    )
    while True:
        try:
            request.urlopen(URL + "/docs").read()
            return server
        except error.URLError:
            time.sleep(0.1)


def ask(seconds, heard):
    """The guest: collects the words until the line ends."""
    try:
        reply = request.urlopen(f"{URL}/say?seconds={seconds}")
        for word in iter(lambda: reply.read(5), b""):
            heard.append(word)
    except (IncompleteRead, OSError):
        pass  # the line is broken


def stop(server):
    """What Cloud Run does with one copy."""
    server.send_signal(signal.SIGTERM)
    begin = time.perf_counter()
    try:
        server.wait(WAIT)
        how = "by itself"
    except subprocess.TimeoutExpired:
        server.kill()
        how = "the plug"
    server.wait()
    return time.perf_counter() - begin, how


def one_test(seconds, limit):
    """One guest, one stop. What did the guest hear?"""
    NOTES.unlink(missing_ok=True)
    server, heard = start(limit), []
    guest = threading.Thread(target=ask, args=(seconds, heard))
    guest.start()
    time.sleep(1.5)
    took, how = stop(server)
    guest.join()
    tidy = NOTES.exists() and "tidied up" in NOTES.read_text()
    return (
        f"{seconds} s",
        f"{limit} s" if limit else "none",
        f"{len(heard)} of {seconds}",
        f"{how}, {took:.1f} s",
        "yes" if tidy else "no",
    )


if __name__ == "__main__":
    line = "{:8}{:11}{:13}{:19}{}".format
    head = ("answer", "own limit", "words heard", "the end")
    print(line(*head, "tidied up"))
    for test in ((3, None), (14, None), (14, "8")):
        print(line(*one_test(*test)))
