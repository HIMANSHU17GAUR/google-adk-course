"""Call the back-office API the way a web app would, with
good tokens, bad tokens and a forged user id.

    python api_demo.py
"""
import threading
import time

import httpx
import uvicorn

from identity import idp
from server import make_api

URL = "http://127.0.0.1:8790"
REFUND = ("Refund D-5005 in full, Rs 6500, the microwave "
          "is dead.")


def start():
    config = uvicorn.Config(make_api(), host="127.0.0.1",
                            port=8790, log_level="warning")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()
    time.sleep(2)


def call(label, path="/chat", token=None, **body):
    headers = {"Authorization": f"Bearer {token}"} if token \
        else {}
    r = httpx.post(URL + path, headers=headers, timeout=120,
                   json={"message": REFUND, **body})
    out = r.json()
    print(f"{label}\n  HTTP {r.status_code}  ", end="")
    if r.status_code != 200:
        print(out["detail"][:70])
    else:
        print(f"user={out['user']}  "
              f"tools={len(out['tools'])}")
        print(f"  reply: {out['reply'][:150]}")
    print()


if __name__ == "__main__":
    start()
    call("1. no token")
    call("2. expired token for priya",
         token=idp.issue("priya", minutes=-1))
    call("3. priya's token, issued for another app",
         token=idp.issue("priya", audience="payroll-app"))
    call("4. arjun (staff), valid token",
         token=idp.issue("arjun"))
    call("5. priya (manager), valid token",
         token=idp.issue("priya"), session_id="s2")
    call("6. no token, /chat-unsafe, body says user_id=priya",
         path="/chat-unsafe", user_id="priya",
         session_id="s3")
