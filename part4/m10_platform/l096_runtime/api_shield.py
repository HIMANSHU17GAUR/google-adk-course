"""The agent's front door, with and without a shield. A stub
stands in for the agent (it only counts what reaches it), so
we can send hundreds of requests at no model cost. The
shield does in code what Cloud Armor, an API gateway and IAP
do in front of a real service.

    python api_shield.py
"""
import asyncio
import re
import time
from collections import defaultdict
from urllib.parse import unquote

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

TOKENS = {"token-arjun": "arjun", "token-meera": "meera"}
MAX_BODY = 16_000              # bytes
PER_MINUTE = 20                # requests per user
SIGNATURES = [re.compile(p, re.I) for p in (
    r"\.\./", r"union\s+select", r"<script", r"'\s*or\s+1=1")]


def make_app(shielded):
    app = FastAPI()
    app.state.reached = 0
    calls = defaultdict(list)

    @app.post("/chat")
    async def chat(request: Request):
        app.state.reached += 1      # the agent would run here
        return {"reply": "ok"}

    @app.middleware("http")
    async def shield(request: Request, call_next):
        if not shielded:
            return await call_next(request)
        url = unquote(str(request.url))
        if any(s.search(url) for s in SIGNATURES):
            return JSONResponse({"error": "blocked"}, 403)
        who = TOKENS.get(request.headers.get("authorization",
                                             "")[7:])
        if who is None:
            return JSONResponse({"error": "sign in"}, 401)
        size = int(request.headers.get("content-length", 0))
        if size > MAX_BODY:
            return JSONResponse({"error": "too large"}, 413)
        now = time.time()
        recent = [t for t in calls[who] if now - t < 60]
        if len(recent) >= PER_MINUTE:
            return JSONResponse({"error": "slow down"}, 429)
        calls[who] = recent + [now]
        return await call_next(request)
    return app


def body(text):
    return {"message": text}


AUTH = {"Authorization": "Bearer token-arjun"}
TRAFFIC = [
    ("5 normal requests", 5, "/chat", AUTH,
     body("Status of A-1001?")),
    ("no token", 1, "/chat", {}, body("hi")),
    ("1 MB prompt", 1, "/chat", AUTH, body("x" * 1_000_000)),
    ("SQL injection in URL", 1, "/chat?id=1'%20or%201=1",
     AUTH, body("hi")),
    ("path traversal in URL", 1, "/chat?f=../../etc/passwd",
     AUTH, body("hi")),
    ("burst: 100 in a row", 100, "/chat", AUTH, body("hi")),
]


async def attack(app):
    transport = httpx.ASGITransport(app=app)
    out = []
    async with httpx.AsyncClient(
            transport=transport,
            base_url="http://agent") as c:
        for label, n, path, headers, data in TRAFFIC:
            before = app.state.reached
            codes = defaultdict(int)
            for _ in range(n):
                r = await c.post(path, json=data,
                                 headers=headers)
                codes[r.status_code] += 1
            out.append((label, dict(codes),
                        app.state.reached - before))
    return out


def main():
    for name, shielded in (("open", False),
                           ("shielded", True)):
        app = make_app(shielded)
        print(f"\n=== {name} front door")
        for label, codes, reached in asyncio.run(attack(app)):
            shown = ", ".join(f"{k}x{v}" for k, v in
                              sorted(codes.items()))
            print(f"  {label:<24}{shown:<18}reached agent: "
                  f"{reached}")
        print(f"  total that reached the agent: "
              f"{app.state.reached}")


if __name__ == "__main__":
    main()
