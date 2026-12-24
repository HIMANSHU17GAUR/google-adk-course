"""A stand-in for Cloud Run on the laptop: one table of services.

python small_cloud.py        it listens only on 127.0.0.1:8140
It keeps what it gets, and starts nothing. Terraform cannot
tell the difference for this one kind of resource.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SERVICES = {}  # full name -> what we were asked to keep


class Door(BaseHTTPRequestHandler):
    def answer(self, value, code=200):
        body = json.dumps(value).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read(self):
        size = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(size) or "{}")

    def done(self, name):
        """Google sends an operation back. Ours is ready."""
        place = name.rsplit("/services/", 1)[0]
        self.answer(
            {
                "name": f"{place}/operations/one",
                "done": True,
                "response": SERVICES.get(name, {}),
            }
        )

    def do_GET(self):
        name = urlparse(self.path).path.removeprefix("/v2/")
        if name in SERVICES:
            return self.answer(SERVICES[name])
        error = {"code": 404, "status": "NOT_FOUND"}
        self.answer({"error": error}, 404)

    def do_POST(self):
        url = urlparse(self.path)
        short = parse_qs(url.query)["serviceId"][0]
        name = f"{url.path.removeprefix('/v2/')}/{short}"
        ready = {"type": "Ready", "state": "CONDITION_SUCCEEDED"}
        state = {"name": name, "terminalCondition": ready}
        SERVICES[name] = {**self.read(), **state}
        self.done(name)

    def do_PATCH(self):
        name = urlparse(self.path).path.removeprefix("/v2/")
        SERVICES[name].update(self.read())
        self.done(name)

    def do_DELETE(self):
        name = urlparse(self.path).path.removeprefix("/v2/")
        SERVICES.pop(name, None)
        self.done(name)

    def log_message(self, *words):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8140), Door).serve_forever()
