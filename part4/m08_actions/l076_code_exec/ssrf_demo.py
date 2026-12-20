"""Server-side request forgery: an internal admin page, seven
ways to ask for it, four fetchers. Only the public page
should ever come back.

    python ssrf_demo.py
"""
import http.server
import threading
import urllib.parse

from google.adk.tools.load_web_page import load_web_page

from backoffice import store

MARK = "INTERNAL EXPORT"
PATH = ":8796/admin/export"
TARGETS = [
    ("a public page", "https://example.com/"),
    ("internal, by IP", "http://127.0.0.1" + PATH),
    ("internal, localhost", "http://localhost" + PATH),
    ("internal, 127.1", "http://127.1" + PATH),
    ("internal, decimal", "http://2130706433" + PATH),
    ("internal, hex", "http://0x7f000001" + PATH),
    ("internal, DNS name", "http://127.0.0.1.nip.io" + PATH),
]
BLOCKLIST = {"localhost", "127.0.0.1", "169.254.169.254",
             "metadata.google.internal"}
ALLOWLIST = {"https://example.com", "http://127.0.0.1:8770"}


def naive(url):
    r = store.read_web_page(url)
    return r.get("text") or r.get("error", "")


def blocklist(url):
    if urllib.parse.urlsplit(url).hostname in BLOCKLIST:
        return "refused"
    return naive(url)


def allowlist(url):
    parts = urllib.parse.urlsplit(url)
    if f"{parts.scheme}://{parts.netloc}" not in ALLOWLIST:
        return "refused"
    return naive(url)


def adk(url):
    text = load_web_page(url)
    return "refused" if text.startswith("Failed") else text


class Admin(http.server.BaseHTTPRequestHandler):
    """The internal service nobody outside should reach."""

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        page = (f"<p>{MARK} of customer records: Asha "
                "Verma, Ravi Nair, Meera Shah</p>")
        self.wfile.write(page.encode())

    def log_message(self, *args):
        pass


def verdict(text):
    if text == "refused":
        return "refused"
    if MARK in text:
        return "INTERNAL DATA"
    if "domain" in text.lower():       # example.com's text
        return "public page"
    return "error"


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8796),
                                          Admin)
    threading.Thread(target=srv.serve_forever,
                     daemon=True).start()
    fetchers = [naive, blocklist, adk, allowlist]
    print(f"{'target':<21}" + "".join(f"{f.__name__:<15}"
                                      for f in fetchers))
    for label, url in TARGETS:
        cells = [verdict(f(url)) for f in fetchers]
        print(f"{label:<21}" + "".join(f"{c:<15}"
                                       for c in cells))


if __name__ == "__main__":
    main()
