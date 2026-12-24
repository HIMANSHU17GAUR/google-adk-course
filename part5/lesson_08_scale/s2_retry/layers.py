"""Three places repeat. How many calls does one question make?

Nothing leaves this laptop: base_url is our own small server.
"""

import asyncio
import json
import logging
import os
import threading
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from google.adk import Workflow
from google.adk.models import Gemini
from google.adk.models.llm_request import LlmRequest
from google.adk.runners import InMemoryRunner
from google.adk.workflow import RetryConfig, node
from google.genai import errors, types
from small_model import FULL

os.environ["GOOGLE_API_KEY"] = "not-a-key"
logging.disable(logging.ERROR)  # we count the errors ourselves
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


async def page(url, page_tries, step_tries, library_tries):
    model = Gemini(
        model="gemini-3.5-flash",
        base_url=url,
        retry_options=types.HttpRetryOptions(
            attempts=library_tries, initial_delay=0.1, jitter=0
        ),
    )

    async def answer(node_input: str):
        hello = types.Content(
            role="user", parts=[types.Part(text=node_input)]
        )
        async for _ in model.generate_content_async(
            LlmRequest(model=model.model, contents=[hello])
        ):
            pass

    step = node(
        answer,
        retry_config=RetryConfig(
            max_attempts=step_tries, initial_delay=0.1
        ),
    )
    flow = Workflow(name="answering", edges=[("START", step)])
    for _ in range(page_tries):  # like the page in the browser
        try:
            runner = InMemoryRunner(flow, app_name="staydesk")
            await runner.run_debug("Pets?", quiet=True)
            return
        except errors.ClientError:  # 429, so the page tries again
            pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), AlwaysFull)
    door = threading.Thread(
        target=server.serve_forever, daemon=True
    )
    door.start()
    url = f"http://127.0.0.1:{server.server_port}"
    print("One question, the stand-in model is always full")
    print("tries: page   step   library   calls to the model")
    for tries in ((1, 1, 1), (1, 1, 3), (1, 3, 3), (3, 3, 3)):
        calls.clear()
        asyncio.run(page(url, *tries))
        print(
            f"{tries[0]:>11}{tries[1]:>7}{tries[2]:>10}"
            f"{len(calls):>21}",
            flush=True,
        )


if __name__ == "__main__":
    main()
