"""ADK's API server, hardened for production: every request
needs a signed token, and may only touch that token's own
user. API docs are hidden; CORS names one origin.

    (started by api_probe.py; or: uvicorn secure_server:app)
"""
import json
import re

import jwt
from google.adk.cli.fast_api import get_fast_api_app

from identity import idp

ORIGIN = "https://backoffice.shop.example"
HIDDEN = {"/docs", "/redoc", "/openapi.json"}


async def deny(send, status, why):
    body = json.dumps({"error": why}).encode()
    head = [(b"content-type", b"application/json")]
    await send({"type": "http.response.start",
                "status": status, "headers": head})
    await send({"type": "http.response.body", "body": body})


async def read_body(receive):
    body, more = b"", True
    while more:
        message = await receive()
        body += message.get("body", b"")
        more = message.get("more_body", False)
    return body


def user_of(scope):
    """The verified user id, or None."""
    auth = dict(scope["headers"]).get(b"authorization", b"")
    token = auth.decode().removeprefix("Bearer ")
    try:
        return idp.verify(token)["sub"]
    except jwt.InvalidTokenError:
        return None


class BindUser:
    """ASGI middleware: authenticate, then bind the request
    to the token's own user."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        path = scope["path"]
        if path in HIDDEN:
            return await deny(send, 404, "not found")
        if scope["method"] == "OPTIONS" or path == "/health":
            return await self.app(scope, receive, send)
        user = user_of(scope)
        if user is None:
            return await deny(send, 401, "sign in first")
        named = re.search(r"/users/([^/]+)", path)
        if named and named.group(1) != user:
            return await deny(send, 403, "not your user")
        if path in ("/run", "/run_sse"):
            body = await read_body(receive)
            claimed = json.loads(body or b"{}").get("user_id")
            if claimed != user:
                return await deny(send, 403, "not your user")
            sent = False

            async def replay():
                nonlocal sent
                if sent:
                    return {"type": "http.disconnect"}
                sent = True
                return {"type": "http.request", "body": body}
            receive = replay
        await self.app(scope, receive, send)


def build():
    inner = get_fast_api_app(agents_dir=".", web=False,
                             allow_origins=[ORIGIN])
    return BindUser(inner)


app = build()
