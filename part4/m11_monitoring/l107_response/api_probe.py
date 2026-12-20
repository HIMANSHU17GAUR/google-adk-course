"""ADK's API server as it ships for development, and the same
server behind secure_server.py: nine requests against both.
One request runs the agent (one model call); the rest only
touch sessions.

    python api_probe.py
"""
import logging
import threading
import time
import warnings

import httpx
import uvicorn
from google.adk.cli.fast_api import get_fast_api_app

import secure_server
from identity import idp

DEV, SAFE = "http://127.0.0.1:8810", "http://127.0.0.1:8811"
APP = "/apps/backoffice/users"
EVIL = "https://evil.example"


def token(user):
    return {"Authorization": "Bearer " + idp.issue(user)}


def serve(app, port):
    config = uvicorn.Config(app, host="127.0.0.1", port=port,
                            log_level="critical")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()


def run_as(user, session):
    text = "What is the status of A-1001?"
    msg = {"role": "user", "parts": [{"text": text}]}
    return {"app_name": "backoffice", "user_id": user,
            "session_id": session, "new_message": msg}


def short(r):
    text = r.text.replace("\n", " ")
    if r.status_code == 200 and "private" in text:
        text = "...'note': 'private refund note'..."
    origin = r.headers.get("access-control-allow-origin")
    extra = f" (CORS allows {origin})" if origin else ""
    return f"{r.status_code} {text[:44]}{extra}"


def probes(base):
    c = httpx.Client(base_url=base, timeout=120)
    arjun, meera = token("arjun"), token("meera")
    note = {"state": {"note": "private refund note"}}
    out = [("list apps, no token", c.get("/list-apps"))]
    r = c.post(f"{APP}/arjun/sessions", json=note,
               headers=arjun)
    out.append(("Arjun saves a private note", r))
    out.append(("read Arjun's sessions, no token",
                c.get(f"{APP}/arjun/sessions")))
    r = c.get(f"{APP}/arjun/sessions", headers=meera)
    out.append(("Meera reads Arjun's sessions", r))
    r = c.post(f"{APP}/priya/sessions", json={},
               headers=meera)
    out.append(("Meera opens a session as Priya", r))
    sid = r.json().get("id", "none") if r.is_success else "x"
    out.append(("Meera runs the agent as Priya",
                c.post("/run", json=run_as("priya", sid),
                       headers=meera)))
    arjun_sid = out[1][1].json().get("id", "none")
    r = c.delete(f"{APP}/arjun/sessions/{arjun_sid}")
    out.append(("delete Arjun's session, no token", r))
    out.append(("cross-site call from evil.example",
                c.options("/list-apps", headers={
                    "Origin": EVIL,
                    "Access-Control-Request-Method": "GET"})))
    out.append(("API docs", c.get("/docs")))
    return out


def main():
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    dev = get_fast_api_app(agents_dir=".", web=False,
                           allow_origins=["*"])
    serve(dev, 8810)
    serve(secure_server.app, 8811)
    time.sleep(3)
    for name, base in (("dev server", DEV),
                       ("secured server", SAFE)):
        print(f"\n=== {name}")
        for label, r in probes(base):
            print(f"  {label:<34}{short(r)}")


if __name__ == "__main__":
    main()
