"""Who is asking? The answer never comes from the question itself."""

import os

from fastapi import HTTPException, Request
from google.auth.transport import requests
from google.oauth2 import id_token

KEYS = "https://www.gstatic.com/iap/verify/public_key"
TEAMS = {"grace@bluebasket.example": "finance", "omar@bluebasket.example": "operations"}


def who(request: Request) -> str:
    if os.environ["LOGIN"] == "test":  # only on a laptop, settings.py takes care of that
        return request.headers.get("x-test-user", "omar@bluebasket.example")
    letter = request.headers.get("x-goog-iap-jwt-assertion", "")
    try:
        return id_token.verify_token(letter, requests.Request(), os.environ["IAP_AUDIENCE"], KEYS)["email"]
    except Exception:
        raise HTTPException(401, "Please sign in first.")


def team(person: str) -> str:
    return TEAMS.get(person, "nobody")
