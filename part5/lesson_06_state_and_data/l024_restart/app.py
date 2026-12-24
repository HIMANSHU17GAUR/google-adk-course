"""StayDesk's server: one page for guests, one for our people."""

import logging
import secrets
from pathlib import Path

from chat import as_stream, for_the_guest, from_the_guest, history
from door import only_our_people
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.events import Event
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types
from pydantic import BaseModel, Field
from settings import settings
from staydesk.agent import root_agent
from staydesk.handover import all_open, close

HERE = Path(__file__).parent
NAMES = {"app_name": "staydesk", "user_id": "guest"}
LIVE = RunConfig(streaming_mode=StreamingMode.SSE)
LOST = "Sorry, I was interrupted. Shall I go on?"
SORRY = "Sorry, something went wrong. Please try again."

if settings.chats_db == "memory":
    chats = InMemorySessionService()  # only for our tests
else:
    chats = SqliteSessionService(settings.chats_db)
runner = Runner(
    app_name="staydesk", agent=root_agent, session_service=chats
)
app = FastAPI(openapi_url=None)
answering_now = set()  # chats that wait for an answer


class Said(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    answer_to: str | None = None


async def open_chat(chat_id):
    names = {**NAMES, "session_id": chat_id}
    return await chats.get_session(
        **names
    ) or await chats.create_session(**names)


def my_chat(request: Request):
    if chat_id := request.cookies.get("chat"):
        return chat_id
    raise HTTPException(400, "Please open the page first.")


@app.get("/")
def page(request: Request):
    answer = FileResponse(HERE / "guest.html")
    if "chat" not in request.cookies:
        answer.set_cookie(
            "chat",
            secrets.token_urlsafe(24),  # nobody can guess it
            httponly=True,
            samesite="strict",
        )
    return answer


@app.get("/{name}.{kind}")
def small_files(name: str, kind: str):
    if f"{name}.{kind}" in ("style.css", "guest.js"):
        return FileResponse(HERE / f"{name}.{kind}")
    raise HTTPException(404)


@app.get("/history")
async def show_history(request: Request):
    chat_id = my_chat(request)
    lines = history(await open_chat(chat_id))
    waiting = lines and lines[-1].get("who") == "you"
    if waiting and chat_id not in answering_now:
        lines.append({"lost": LOST})  # nobody works on it
    return lines


@app.post("/say")
async def say(said: Said, request: Request):
    chat_id = my_chat(request)
    if chat_id in answering_now:
        raise HTTPException(409, "One message at a time.")
    answering_now.add(chat_id)
    return StreamingResponse(
        answer(chat_id, said), media_type="text/event-stream"
    )


async def answer(chat_id, said):
    """Sends every piece at the moment when it arrives."""
    try:
        await open_chat(chat_id)
        async for event in runner.run_async(
            user_id="guest",
            session_id=chat_id,
            new_message=from_the_guest(said.text, said.answer_to),
            run_config=LIVE,
        ):
            for message in for_the_guest(event):
                yield as_stream(message)
    except Exception:
        logging.exception("StayDesk could not answer")
        yield as_stream({"text": SORRY})
    finally:
        answering_now.discard(chat_id)


# The page of the front desk. Three doors, and one lock.
LOCKED = [Depends(only_our_people)]


class Help(BaseModel):
    text: str = ""
    close: bool = False


@app.get("/desk", dependencies=LOCKED)
def desk():
    return FileResponse(HERE / "desk.html")


@app.get("/tickets", dependencies=LOCKED)
def tickets():
    return [dict(row) for row in all_open()]


@app.post("/tickets/{number}", dependencies=LOCKED)
async def help_guest(number: int, given: Help):
    ticket = next(
        (t for t in all_open() if t["id"] == number), None
    )
    if not ticket:
        raise HTTPException(404, "This ticket is closed.")
    if given.text:
        words = types.Content(
            role="model", parts=[types.Part(text=given.text)]
        )
        await chats.append_event(
            await open_chat(ticket["session"]),
            Event(author="Meera", content=words),
        )
    if given.close:
        close(number)
    return {"ok": True}
