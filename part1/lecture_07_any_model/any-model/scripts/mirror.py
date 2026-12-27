"""A mirror: a small server that shows what ADK really sends to a model."""

import asyncio
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from google.adk.models import Gemini
from google.adk.models.lite_llm import LiteLlm

from agents.help_desk.agent import root_agent
from scripts.helper import ask

ANSWER = '{"next_step": "customer", "text": "Hello from the mirror"}'


class Mirror(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        print("address:", self.path)
        for name, value in body.items():
            print(f"{name}: {json.dumps(value)[:92]}")
        openai = {"choices": [{"index": 0, "finish_reason": "stop",
                               "message": {"role": "assistant", "content": ANSWER}}]}
        google = {"candidates": [{"finishReason": "STOP",
                                  "content": {"role": "model", "parts": [{"text": ANSWER}]}}]}
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(google if "contents" in body else openai).encode())

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", 8098), Mirror)
threading.Thread(target=server.serve_forever, daemon=True).start()

if sys.argv[1] == "gemini":
    model = Gemini(model="gemini-3.8-flash", base_url="http://localhost:8098")
else:
    model = LiteLlm(model="openai/any-model", api_base="http://localhost:8098/v1", api_key="none")

agent = root_agent.clone(update={"model": model})
print("answer:", asyncio.run(ask(agent, "K-104 shows E07.")).text)
