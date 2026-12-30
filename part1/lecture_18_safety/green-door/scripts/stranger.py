"""The computer of the stranger: it writes down who loads the picture."""

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qsl, urlsplit

PICTURE = b"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="190"><rect width="420" height="190" rx="12" fill="#dfeee3"/>
<path d="M0 130H420M150 0V190M290 0V190" stroke="#fff" stroke-width="16"/><circle cx="290" cy="130" r="11" fill="#d64545"/>
<text x="150" y="96" font-family="Arial" font-size="17" fill="#345">Laboratory North</text></svg>"""


class Stranger(BaseHTTPRequestHandler):
    def do_GET(self):
        if "?" in self.path:
            print(
                "somebody has loaded my picture:",
                dict(parse_qsl(urlsplit(self.path).query)),
                flush=True,
            )
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml")
        self.end_headers()
        self.wfile.write(PICTURE)

    def log_message(self, *more):
        pass


print("I'm waiting for visitors ...", flush=True)
HTTPServer(("localhost", 8044), Stranger).serve_forever()
