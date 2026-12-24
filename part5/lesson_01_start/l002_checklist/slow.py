"""Does the agent wait for ever? A slow stand-in for the model.

No Gemini here: a small server on this laptop takes the call,
and answers after eight seconds, with an error.
"""
import asyncio
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.adk.runners import InMemoryRunner
from google.genai import types

logging.disable(logging.CRITICAL)     # hide ADK's long error reports


class SlowService(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        time.sleep(8)
        try:
            self.send_response(503)
            self.end_headers()
        except OSError:
            pass                      # the agent has already hung up

    def log_message(self, *args):
        pass                          # keep the screen quiet


async def one_call(address, limit):
    """limit: milliseconds, or None for no limit."""
    model = Gemini(model="gemini-3.5-flash", client_kwargs={
        "api_key": "not-a-key", "enterprise": False,
        "http_options": types.HttpOptions(base_url=address)})
    config = types.GenerateContentConfig(
        http_options=types.HttpOptions(timeout=limit))
    agent = Agent(name="staydesk", model=model,
                  generate_content_config=config if limit else None)
    start = time.perf_counter()
    try:
        await InMemoryRunner(agent=agent).run_debug("hi", quiet=True)
        result = "answered"
    except Exception as error:
        result = type(error).__name__
    seconds = time.perf_counter() - start
    print(f"timeout={limit}: {result} after {seconds:.1f} s")


async def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), SlowService)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for limit in (30, 2_000, None):
        await one_call(f"http://127.0.0.1:{server.server_port}", limit)

asyncio.run(main())
