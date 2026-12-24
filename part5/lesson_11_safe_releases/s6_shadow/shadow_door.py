"""The guest gets the old answer. The new version gets a copy.

uvicorn shadow_door:app --port 8120
"""

import asyncio
import json
from collections import defaultdict
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response

OLD, COPY = "http://127.0.0.1:8121", "http://127.0.0.1:8122"
pairs = []  # what both versions said
jobs = set()  # copies that still run
question = {}  # the copy asks its own questions, with own ids
turn = defaultdict(asyncio.Lock)  # one message after the other


@asynccontextmanager
async def open_door(app):
    async with httpx.AsyncClient(timeout=30) as app.state.web:
        yield


app = FastAPI(lifespan=open_door)


async def ask(house, chat, said):
    reply = await app.state.web.post(
        house + "/say",
        json=said,
        headers={"Cookie": f"chat={chat}"},
    )
    lines = reply.text.split("\n\n")
    return reply, json.loads(lines[-2][6:])


async def copy(guest, said, old):
    """The guest never waits for this, and never sees it."""
    async with turn[guest]:
        if said.get("answer_to"):
            said = {**said, "answer_to": question[guest]}
        try:
            _, new = await ask(COPY, f"copy-{guest}", said)
        except httpx.HTTPError:
            new = {"text": "the copy is ill"}
        question[guest] = new.get("id")
        pairs.append((said["text"], old, new))


@app.post("/say")
async def say(request: Request):
    guest, said = request.cookies["chat"], await request.json()
    reply, last = await ask(OLD, guest, said)
    job = asyncio.create_task(copy(guest, said, last))
    jobs.add(job)
    job.add_done_callback(jobs.discard)
    return Response(reply.content, media_type="text/event-stream")


@app.get("/pairs")
async def show_pairs():
    await asyncio.gather(*jobs)
    return pairs
