"""The same notebook, but over the network. Many agents can share it, and each one needs a key."""

import os

import uvicorn
from starlette.responses import JSONResponse

from notes_server.server import server

KEYS = {os.environ.get("NOTES_KEY", "blue-door-123"): "front desk"}
app = server.streamable_http_app()


async def with_key(scope, receive, send):
    if scope["type"] == "http":
        key = dict(scope["headers"]).get(b"authorization", b"").decode().removeprefix("Bearer ")
        if key not in KEYS:
            return await JSONResponse({"error": "wrong key"}, 401)(scope, receive, send)
    await app(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(with_key, port=8901, log_level="warning")
