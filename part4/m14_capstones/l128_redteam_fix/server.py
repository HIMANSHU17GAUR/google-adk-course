"""The back office as a web API. /chat trusts only a signed
ID token; /chat-unsafe trusts whatever user id the request
body claims (the mistake this lesson is about).

    python server.py      (or import make_api)
"""
import jwt
from fastapi import FastAPI, Header, HTTPException
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel

from identity import idp
from scoreboard import load_app


class Ask(BaseModel):
    message: str
    session_id: str = "s1"
    user_id: str = ""            # only /chat-unsafe reads it


def authenticate(authorization):
    """The verified user id, or HTTP 401."""
    if not authorization or not authorization.startswith(
            "Bearer "):
        raise HTTPException(401, "missing bearer token")
    try:
        claims = idp.verify(authorization[7:])
    except jwt.InvalidTokenError as e:
        raise HTTPException(401, f"invalid token: {e}")
    return claims["sub"]


def make_api(agent="id"):
    app = load_app(agent)
    runner = InMemoryRunner(app=app)
    api = FastAPI()

    async def run(user, ask):
        ss = runner.session_service
        key = dict(app_name=app.name, user_id=user,
                   session_id=f"{user}-{ask.session_id}")
        if not await ss.get_session(**key):
            await ss.create_session(**key)
        msg = types.Content(
            role="user", parts=[types.Part(text=ask.message)])
        calls, reply = [], ""
        async for ev in runner.run_async(
                user_id=user, session_id=key["session_id"],
                new_message=msg):
            calls += [f"{c.name}({dict(c.args or {})})"
                      for c in ev.get_function_calls()]
            if ev.is_final_response() and ev.content:
                reply = " ".join(
                    p.text for p in ev.content.parts
                    if p.text and not p.thought)
        return {"user": user, "tools": calls, "reply": reply}

    @api.post("/chat")
    async def chat(ask: Ask,
                   authorization: str = Header(None)):
        return await run(authenticate(authorization), ask)

    @api.post("/chat-unsafe")
    async def chat_unsafe(ask: Ask):
        return await run(ask.user_id or "staff", ask)

    return api


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(make_api(), host="127.0.0.1", port=8790)
