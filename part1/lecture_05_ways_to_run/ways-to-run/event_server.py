"""A server for messages from other systems. Each caller must show a secret."""

import os
import secrets

import uvicorn
from fastapi import HTTPException, Request
from google.adk.cli.fast_api import get_fast_api_app


def check(request: Request):
    """Runs before each message. For a wrong secret, the door stays closed."""
    shown = request.headers.get("x-shop-secret", "")
    if not secrets.compare_digest(shown, os.environ["SHOP_SECRET"]):
        raise HTTPException(401, "Who are you?")


app = get_fast_api_app(
    agents_dir="agents",
    web=False,
    trigger_sources=["pubsub"],
    trigger_auth_verifier=check,
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
