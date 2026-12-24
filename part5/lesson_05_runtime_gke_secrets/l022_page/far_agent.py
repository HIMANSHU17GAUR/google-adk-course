"""StayDesk, far away in Agent Runtime. We only have its number."""

import json
import os

import agentplatform
import google.auth
import httpx
from google.adk.events import Event
from google.auth.transport.requests import Request

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
REGION = "us-central1"
HOME = (
    f"projects/{PROJECT}/locations/{REGION}/"
    f"reasoningEngines/{os.environ['STAYDESK_NUMBER']}"
)
client = agentplatform.Client(project=PROJECT, location=REGION)
staydesk = client.runtimes.get(name=HOME)

SAY = f"https://{REGION}-aiplatform.googleapis.com/v1/{HOME}"
badge, _ = google.auth.default(
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)
LIVE = {"streaming_mode": "sse"}  # send every piece at once
known = {}  # guest -> chat: only to be faster, never needed


async def chat_of(guest):
    """Every guest has one chat. Agent Runtime remembers it."""
    if guest not in known:
        old = await staydesk.async_list_sessions(user_id=guest)
        if old["sessions"]:
            known[guest] = old["sessions"][0]["id"]
        else:
            new = await staydesk.async_create_session(
                user_id=guest
            )
            known[guest] = new["id"]
    return known[guest]


async def ask(guest, content):
    """Sends the message, and gives back one event after another."""
    if not badge.valid:
        badge.refresh(Request())
    message = content.model_dump(exclude_none=True, mode="json")
    body = {
        "class_method": "async_stream_query",
        "input": {
            "user_id": guest,
            "session_id": await chat_of(guest),
            "message": message,
            "run_config": LIVE,
        },
    }
    async with httpx.AsyncClient(timeout=60) as web:
        async with web.stream(
            "POST",
            SAY + ":streamQuery?alt=sse",
            json=body,
            headers={"Authorization": f"Bearer {badge.token}"},
        ) as reply:
            reply.raise_for_status()
            async for line in reply.aiter_lines():
                if line:  # one line is one event
                    event = Event.model_validate(json.loads(line))
                    if event.error_code:
                        raise RuntimeError(event.error_code)
                    yield event


async def everything(guest):
    """The full chat, for a page that was reloaded."""
    session = await staydesk.async_get_session(
        user_id=guest, session_id=await chat_of(guest)
    )
    return [Event.model_validate(e) for e in session["events"]]
