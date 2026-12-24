"""A server whose answers need as many seconds as you ask for."""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

NOTES = Path(__file__).with_name("notes.txt")


def note(text):
    with NOTES.open("a") as notes:
        notes.write(text + "\n")


@asynccontextmanager
async def life(app):
    yield  # here the server works
    note("tidied up")  # after the last guest


app = FastAPI(lifespan=life)


@app.get("/say")
def say(seconds: int):
    async def answer():
        """One word each second. The words are invented."""
        try:
            for _ in range(seconds):
                await asyncio.sleep(1)
                yield "word "
        except asyncio.CancelledError:  # the time is over
            note("one answer was cut")
            raise

    return StreamingResponse(answer(), media_type="text/plain")
