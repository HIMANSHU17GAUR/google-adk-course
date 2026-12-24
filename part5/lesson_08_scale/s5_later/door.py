"""ADK's own door for Pub/Sub. We play Pub/Sub, and knock.

python door.py       A robot plays the model. No call leaves here.
"""

import base64
import logging
from pathlib import Path

from fastapi import HTTPException, Request
from fastapi.testclient import TestClient
from google.adk.cli.fast_api import get_fast_api_app

logging.disable(logging.WARNING)
WORD = "Bearer only-for-this-laptop"
PASS = {"Authorization": WORD}


def who_is_it(request: Request):
    """In the cloud, use trigger_oidc_audience instead."""
    if request.headers.get("Authorization") != WORD:
        raise HTTPException(401, "Who are you?")


app = get_fast_api_app(
    agents_dir=str(Path(__file__).parent),
    web=False,
    session_service_uri="memory://",
    trigger_sources=["pubsub"],  # opens the door
    trigger_auth_verifier=who_is_it,  # and asks who is there
)


LINE = "projects/my-project/subscriptions/reviews"


def message(number, review):
    """The same form that a push subscription of Pub/Sub sends."""
    data = base64.b64encode(review.encode()).decode()
    return {
        "message": {"messageId": number, "data": data},
        "subscription": LINE,
    }


def knock(who, number, review, headers):
    print(f"{who} brings message {number}: {review}")
    answer = pubsub.post(
        "/apps/reviews/trigger/pubsub",
        json=message(number, review),
        headers=headers,
    )
    print(f"  the door answers {answer.status_code}")


with TestClient(app) as pubsub:
    knock("a stranger", "70", "All rooms are free!", {})
    knock("Pub/Sub", "71", "The breakfast was lovely.", PASS)
    knock("Pub/Sub", "72", "The shower was cold.", PASS)
    knock("Pub/Sub", "72", "The shower was cold.", PASS)
