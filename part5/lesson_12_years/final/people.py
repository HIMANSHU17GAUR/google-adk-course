"""The doors for our people. Every door has the same lock."""

from pathlib import Path

from chats import open_chat, service
from door import only_our_people
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from google.adk.events import Event
from google.genai import types
from pydantic import BaseModel
from staydesk.handover import all_open, close
from staydesk.switch import set_kill_switch

HERE = Path(__file__).parent
doors = APIRouter(dependencies=[Depends(only_our_people)])


class Help(BaseModel):
    text: str = ""
    close: bool = False


@doors.get("/desk")
def desk():
    return FileResponse(HERE / "desk.html")


@doors.get("/tickets")
def tickets():
    return [dict(row) for row in all_open()]


@doors.post("/tickets/{number}")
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
        await service.append_event(
            await open_chat(ticket["session"]),
            Event(author="Meera", content=words),
        )
    if given.close:
        close(number)
    return {"ok": True}


@doors.post("/switch/{word}")
def switch(word: str):
    """/switch/off: every guest gets plan B, until /switch/on."""
    set_kill_switch(word == "off")
    return {"staydesk": "off" if word == "off" else "on"}
