"""A2A between two agents. The supplier's pricing agent is
served three ways, then called with no token, a wrong token
and the right one. Real model on the supplier side.

  open       no security at all
  declared   the agent card lists a bearer scheme, nothing
             else changes
  enforced   the card lists it and a middleware checks it

    python a2a_demo.py
"""
import asyncio
import logging
import threading
import time
import warnings

import httpx
import uvicorn
from a2a.types import HTTPAuthSecurityScheme, SecurityScheme
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice.supplier_agent import supplier

TOKEN = "demo-token"          # in production: Secret Manager
CARD = "/.well-known/agent-card.json"
ASK = "Quote for 5 electric kettles, please."
BEARER = {"bearer": SecurityScheme(
    http_auth_security_scheme=HTTPAuthSecurityScheme(
        scheme="bearer"))}
SERVERS = {"open": (8799, False, False),
           "declared": (8800, True, False),
           "enforced": (8801, True, True)}
CALLERS = {"no token": None, "wrong token": "guess",
           "right token": TOKEN}


class RequireToken:
    """ASGI middleware: every call except the public agent
    card needs the bearer token. The card can describe a
    security scheme; this is what enforces it."""

    def __init__(self, app, token):
        self.app, self.want = app, f"Bearer {token}".encode()

    async def __call__(self, scope, receive, send):
        if (scope["type"] == "http"
                and not scope["path"].endswith(CARD)):
            got = dict(scope["headers"]).get(b"authorization")
            if got != self.want:
                await send({"type": "http.response.start",
                            "status": 401, "headers": []})
                await send({"type": "http.response.body",
                            "body": b"unauthorized"})
                return
        await self.app(scope, receive, send)


def serve(port, declare, enforce):
    schemes = BEARER if declare else None
    skill_rule = [{"bearer": []}] if declare else None
    app = to_a2a(supplier, host="127.0.0.1", port=port,
                 security_schemes=schemes,
                 default_skill_security=skill_rule)
    if enforce:
        app = RequireToken(app, TOKEN)
    config = uvicorn.Config(app, host="127.0.0.1", port=port,
                            log_level="error")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()


async def call(port, token):
    headers = ({"Authorization": f"Bearer {token}"}
               if token else {})
    client = httpx.AsyncClient(headers=headers, timeout=60)
    remote = RemoteA2aAgent(
        name="supplier", httpx_client=client,
        agent_card=f"http://127.0.0.1:{port}{CARD}")
    runner = InMemoryRunner(agent=remote, app_name="buyer")
    s = await runner.session_service.create_session(
        app_name="buyer", user_id="arjun")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    reply = ""
    try:
        async for ev in runner.run_async(
                user_id="arjun", session_id=s.id,
                new_message=msg):
            if ev.error_message:
                reply = f"error: {ev.error_message}"
            if ev.content and ev.content.parts:
                reply = " ".join(p.text or "" for p in
                                 ev.content.parts).strip()
    except Exception as e:                # refused, or down
        reply = f"error: {type(e).__name__}"
    return " ".join(reply.split())


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    for port, declare, enforce in SERVERS.values():
        serve(port, declare, enforce)
    time.sleep(2)
    for name, (port, _, _) in SERVERS.items():
        url = f"http://127.0.0.1:{port}{CARD}"
        card = httpx.get(url).json()
        schemes = list(card.get("securitySchemes", {}))
        print(f"{name:<9} card: {card['name']}, "
              f"security schemes: {schemes or 'none'}")
    print(f"\n{'server':<11}{'caller':<13}result")
    for name, (port, _, _) in SERVERS.items():
        for who, token in CALLERS.items():
            reply = asyncio.run(call(port, token))
            print(f"{name:<11}{who:<13}{reply[:60]}")


if __name__ == "__main__":
    main()
