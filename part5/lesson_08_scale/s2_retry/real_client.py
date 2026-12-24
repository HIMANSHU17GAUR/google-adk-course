"""ADK's real Gemini class, and a stand-in server that is full.

Nothing leaves this laptop: base_url is our own small server.
"""

import asyncio
import json
import os
import threading
import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from google.adk.models import Gemini
from google.adk.models.llm_request import LlmRequest
from google.genai import errors, types
from small_model import FULL

os.environ["GOOGLE_API_KEY"] = "not-a-key"
moments = []  # when did a call arrive?


class AlwaysFull(BaseHTTPRequestHandler):
    def do_POST(self):
        moments.append(time.perf_counter())
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(429)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(FULL).encode())

    def log_message(self, *_):
        pass


async def ask(url, options):
    model = Gemini(
        model="gemini-3.5-flash",
        base_url=url,
        retry_options=options,
    )
    hello = types.Content(
        role="user", parts=[types.Part(text="Hi")]
    )
    request = LlmRequest(model=model.model, contents=[hello])
    try:
        async for _ in model.generate_content_async(request):
            pass
    except errors.ClientError as error:
        return error.code


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), AlwaysFull)
    door = threading.Thread(
        target=server.serve_forever, daemon=True
    )
    door.start()
    url = f"http://127.0.0.1:{server.server_port}"
    print("ADK's real Gemini class, a stand-in server: only 429")
    print(
        f"{'retry_options':<29}calls  error  waits in seconds"
    )
    for name, options in {
        "None (the default)": None,
        "attempts=3": types.HttpRetryOptions(attempts=3),
        "HttpRetryOptions()": types.HttpRetryOptions(),
    }.items():
        moments.clear()
        code = asyncio.run(ask(url, options))
        gaps = [b - a for a, b in zip(moments, moments[1:])]
        waits = ", ".join(f"{gap:.1f}" for gap in gaps) or "-"
        print(
            f"{name:<29}{len(moments):>5}{code:>7}  {waits}",
            flush=True,
        )


if __name__ == "__main__":
    main()
