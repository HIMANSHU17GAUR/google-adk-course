"""A tiny bank for our tests. It works, but it answers slowly."""

import json
import threading
import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

charges = []  # what the bank really took
receipts = {}  # the answer for each key that it has seen
delays = []  # seconds to wait before each answer


class Bank(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        order = json.loads(self.rfile.read(size))
        key = self.headers.get("Idempotency-Key")
        if key in receipts:
            receipt = receipts[key]  # seen before: no new charge
        else:
            charges.append(order["rupees"])
            receipt = {"receipt": f"R-{len(charges)}"}
            if key:
                receipts[key] = receipt
        # The money has moved. Only now comes the slow answer.
        time.sleep(delays.pop(0) if delays else 0)
        try:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(receipt).encode())
        except BrokenPipeError:
            pass  # nobody waits for us any more

    def log_message(self, *args):
        pass


def open_bank(slow_answers):
    """Starts the bank. Returns its address."""
    charges.clear()
    receipts.clear()
    delays[:] = slow_answers
    server = ThreadingHTTPServer(("127.0.0.1", 0), Bank)
    threading.Thread(
        target=server.serve_forever, daemon=True
    ).start()
    return f"http://127.0.0.1:{server.server_port}"
