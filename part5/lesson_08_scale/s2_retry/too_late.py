"""A limit of 1 second and three tries: how long is it?

Nothing leaves this laptop: base_url is our own small server.
"""

import asyncio
import os
import threading
import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from google.adk.models import Gemini
from google.adk.models.llm_request import LlmRequest
from google.genai import _api_client, types

os.environ["GOOGLE_API_KEY"] = "not-a-key"
calls = []


class NeverInTime(BaseHTTPRequestHandler):
    def do_POST(self):
        calls.append(time.perf_counter())
        time.sleep(4)  # nobody waits so long

    def log_message(self, *_):
        pass


async def ask(url):
    model = Gemini(model="gemini-3.5-flash", base_url=url)
    hello = types.Content(
        role="user", parts=[types.Part(text="Hi")]
    )
    request = LlmRequest(model=model.model, contents=[hello])
    request.config.http_options = types.HttpOptions(
        timeout=1_000,  # milliseconds
        retry_options=types.HttpRetryOptions(attempts=3),
    )
    try:
        async for _ in model.generate_content_async(request):
            pass
    except Exception:  # a different one in each web library
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), NeverInTime)
    server.daemon_threads = True
    door = threading.Thread(
        target=server.serve_forever, daemon=True
    )
    door.start()
    url = f"http://127.0.0.1:{server.server_port}"
    print("limit 1 second, attempts=3, the server never answers")
    print("web library    calls   all together")
    for library in ("aiohttp", "httpx"):
        # httpx is used when aiohttp is not installed
        _api_client.has_aiohttp = library == "aiohttp"
        calls.clear()
        start = time.perf_counter()
        asyncio.run(ask(url))
        took = time.perf_counter() - start
        print(
            f"{library:<12}{len(calls):>8}{took:>13.1f} s",
            flush=True,
        )


if __name__ == "__main__":
    main()
