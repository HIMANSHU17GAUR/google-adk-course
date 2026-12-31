"""Who is asking? The answer never comes from the question itself.
LOGIN=test     only on a laptop
LOGIN=company  a signed letter from the login of the company, for example Entra ID, Okta or Keycloak"""

import os
from functools import cache

import jwt
from fastapi import HTTPException, Request

TEAMS = {"grace@bluebasket.example": "finance", "omar@bluebasket.example": "operations"}


@cache
def keys():
    return jwt.PyJWKClient(os.environ["LOGIN_KEYS"])  # the public keys of the company login


def read(letter: str) -> dict:
    """Four checks: the signature, who wrote it, for whom, and is it still valid?"""
    return jwt.decode(
        letter,
        keys().get_signing_key_from_jwt(letter).key,
        algorithms=["RS256"],
        issuer=os.environ["LOGIN_ISSUER"],
        audience=os.environ["LOGIN_AUDIENCE"],
        options={"require": ["exp", "iss", "aud", "email"]},
    )


def who(request: Request) -> str:
    if os.environ["LOGIN"] == "test":
        return request.headers.get("x-test-user", "omar@bluebasket.example")
    try:
        return read(request.headers.get("authorization", "").removeprefix("Bearer "))["email"]
    except Exception as e:
        print("no entry:", type(e).__name__, flush=True)  # the reason is for us, and not for the visitor
        raise HTTPException(401, "Please sign in first.")


def team(person: str) -> str:
    return TEAMS.get(person, "nobody")
