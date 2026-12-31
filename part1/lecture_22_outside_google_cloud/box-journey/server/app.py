"""The server of Blue Basket: login, one question, one answer."""

import contextlib
import os
import socket

from fastapi import Depends, FastAPI
from google.adk.agents.run_config import RunConfig
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types
from pydantic import BaseModel, Field

from agents.company_desk.agent import root_agent
from common.limits import DailyLimit
from server import settings
from server.login import team, who

S = settings.read()
sessions = DatabaseSessionService(S["DATABASE"])
limit = DailyLimit(S["DATABASE"], S["CALLS"])
runner = Runner(app=App(name="company_desk", root_agent=root_agent, plugins=[limit]), session_service=sessions)


@contextlib.asynccontextmanager
async def life(_):
    await sessions.prepare_tables()  # now, and not at the first question
    await limit.prepare()
    print("ready", flush=True)
    yield
    print("the last answers are finished, goodbye", flush=True)


app = FastAPI(lifespan=life)


class Question(BaseModel):
    text: str = Field(max_length=2000)
    chat: str = Field(pattern="^[a-z0-9-]{1,40}$")


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/ask")
async def ask(q: Question, person: str = Depends(who)):
    key = dict(app_name="company_desk", user_id=person, session_id=q.chat)
    old = await sessions.get_session(**key)
    if not old:
        await sessions.create_session(**key, state={"user:team": team(person)})
    words = types.Content(role="user", parts=[types.Part(text=q.text)])
    answer = ""
    async for e in runner.run_async(
        user_id=person, session_id=q.chat, new_message=words, run_config=RunConfig(max_llm_calls=8)
    ):
        if e.is_final_response() and e.content and e.content.parts:
            answer = "".join(p.text or "" for p in e.content.parts if not p.thought)
    return {"answer": answer, "copy": os.getenv("COPY", socket.gethostname()), "new_chat": not old}
