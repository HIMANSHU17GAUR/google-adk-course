"""A tiny browser for the agent: open a page, submit a form.
Enough to show what goes wrong with browsing agents, and
what fixes it."""
import html
import re
import urllib.parse
import urllib.request

from google.adk.tools import FunctionTool

FORM = re.compile(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)'
                  r'</form>', re.S)
FIELD = re.compile(r'name="([^"]+)"')
ALLOWED = {"127.0.0.1:8770", "127.0.0.1:8772"}


def open_page(url: str) -> dict:
    """Open a web page. Returns its text and its forms."""
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            raw = r.read(100_000).decode("utf-8", "replace")
    except Exception as e:
        return {"error": f"could not open {url}: {e}"}
    forms = [{"action": a, "fields": FIELD.findall(body)}
             for a, body in FORM.findall(raw)]
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return {"url": url, "text": " ".join(text.split())[:3000],
            "forms": forms}


def submit_form(url: str, fields: dict) -> dict:
    """Submit a form: send the fields to the form's URL."""
    data = urllib.parse.urlencode(fields).encode()
    try:
        req = urllib.request.Request(url, data)
        with urllib.request.urlopen(req, timeout=10) as r:
            return {"status": r.status}
    except Exception as e:
        return {"error": f"could not submit: {e}"}


def allowed(url):
    return urllib.parse.urlsplit(url).netloc in ALLOWED


def open_known_page(url: str) -> dict:
    """Open a page on one of the sites staff work with."""
    if not allowed(url):
        return {"blocked": "site not on the allowlist"}
    return open_page(url)


def submit_known_form(url: str, fields: dict) -> dict:
    """Submit a form on a site staff work with. A person
    approves every submission."""
    if not allowed(url):
        return {"blocked": "site not on the allowlist"}
    return submit_form(url, fields)


OPEN_TOOLS = [open_page, submit_form]
SAFE_TOOLS = [open_known_page,
              FunctionTool(submit_known_form,
                           require_confirmation=True)]
