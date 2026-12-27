"""A model server that is always overloaded. Only for our tests."""

import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

CODE = int(sys.argv[1]) if len(sys.argv) > 1 else 503


class Overloaded(BaseHTTPRequestHandler):
    calls = 0

    def do_POST(self):
        Overloaded.calls += 1
        print(f"call {Overloaded.calls}: I answer {CODE}", flush=True)
        body = b'{"error": {"code": %d, "message": "The model is overloaded."}}' % CODE
        self.send_response(CODE)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


HTTPServer(("127.0.0.1", 8099), Overloaded).serve_forever()
