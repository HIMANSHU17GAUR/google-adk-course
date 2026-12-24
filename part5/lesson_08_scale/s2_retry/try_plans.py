"""Both plans, and a stand-in server that is always full.

Nothing leaves this laptop: the address is our own small server.
"""

import asyncio
import json
import logging
import os
import threading
import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from google.adk.runners import InMemoryRunner
from google.genai import errors
from small_model import FULL
from two_plans import CHAT, NIGHT, desk

logging.disable(logging.ERROR)  # we count the errors ourselves
os.environ["GOOGLE_API_KEY"] = "not-a-key"
calls = []


class AlwaysFull(BaseHTTPRequestHandler):
    def do_POST(self):
        calls.append(1)
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(429)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(FULL).encode())

    def log_message(self, *_):
        pass


async def ask(plan):
    runner = InMemoryRunner(desk(plan), app_name="staydesk")
    try:
        await runner.run_debug("Is a room free?", quiet=True)
    except errors.ClientError as error:
        return error.code


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), AlwaysFull)
    door = threading.Thread(
        target=server.serve_forever, daemon=True
    )
    door.start()
    url = f"http://127.0.0.1:{server.server_port}"
    os.environ["GOOGLE_GEMINI_BASE_URL"] = url
    print("stand-in server, always full")
    print("plan     calls   error   gives up after")
    for name, plan in (("chat", CHAT), ("night", NIGHT)):
        calls.clear()
        start = time.perf_counter()
        code = asyncio.run(ask(plan))
        took = time.perf_counter() - start
        print(
            f"{name:<6}{len(calls):>8}{code:>8}{took:>15.1f} s",
            flush=True,
        )


if __name__ == "__main__":
    main()
