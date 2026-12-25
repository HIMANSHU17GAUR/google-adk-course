"""StayDesk's server: the page for our guests."""

import logging
import secrets
from pathlib import Path

from chat import as_stream, for_the_guest, from_the_guest, history
from chats import LIVE, NAMES, open_chat, runner
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from people import doors
from pydantic import BaseModel, Field
from staydesk import handover, logbook

HERE = Path(__file__).parent
LOST = "Sorry, I was interrupted. Shall I go on?"
SORRY = "Sorry, I cannot answer now. " + handover.PHONE

logbook.start()
app = FastAPI(openapi_url=None)  # no help pages for strangers
app.include_router(doors)
answering_now = set()  # chats that wait for an answer


class Said(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    answer_to: str | None = None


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


@app.get("/health")
def health():
    """The platform asks: does this process still answer?"""
    return {"alive": True}  # never ask the database here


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
            user_id=NAMES["user_id"],
            session_id=chat_id,
            new_message=from_the_guest(said.text, said.answer_to),
            run_config=LIVE,
        ):
            for message in for_the_guest(event):
                yield as_stream(message)
    except Exception:  # the last net: no model, no database
        logging.exception("StayDesk could not answer")
        fire = handover.DANGER.search(said.text)
        words = handover.HELP if fire else SORRY
        yield as_stream({"text": words})
    finally:
        answering_now.discard(chat_id)
