"""The page of the guests. The agent is somewhere else."""

import logging
import secrets
from pathlib import Path
from types import SimpleNamespace

from chat import as_stream, for_the_guest, from_the_guest, history
from far_agent import ask, everything
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

HERE = Path(__file__).parent
SORRY = "Sorry, something went wrong. Please try again."
app = FastAPI()
answering_now = set()  # guests that wait for an answer


class Said(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    answer_to: str | None = None


def guest_of(request: Request):
    """The cookie is the only key to a chat."""
    if guest := request.cookies.get("guest"):
        return guest
    raise HTTPException(400, "Please open the page first.")


@app.get("/")
def page(request: Request):
    answer = FileResponse(HERE / "guest.html")
    if "guest" not in request.cookies:
        answer.set_cookie(
            "guest",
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
    events = await everything(guest_of(request))
    return history(SimpleNamespace(events=events))


@app.post("/say")
async def say(said: Said, request: Request):
    guest = guest_of(request)
    if guest in answering_now:
        raise HTTPException(409, "One message at a time.")
    answering_now.add(guest)
    return StreamingResponse(
        answer(guest, said), media_type="text/event-stream"
    )


async def answer(guest, said):
    """Every piece from far away goes on to the browser."""
    try:
        words = from_the_guest(said.text, said.answer_to)
        async for event in ask(guest, words):
            for message in for_the_guest(event):
                yield as_stream(message)
    except Exception:
        logging.exception("StayDesk could not answer")
        yield as_stream({"text": SORRY})
    finally:
        answering_now.discard(guest)
