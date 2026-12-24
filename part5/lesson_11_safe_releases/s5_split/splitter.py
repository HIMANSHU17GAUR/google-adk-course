"""The door before the two versions. It shares out the guests.

uvicorn splitter:app --port 8110
"""

import hashlib
from collections import Counter
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response

ROOMS = {
    "old": "http://127.0.0.1:8111",
    "new": "http://127.0.0.1:8112",
}
SORRY = "something went wrong"
share = {"new": 0}  # how many of 100 guests get the new version
seen = Counter()


def number_of(guest):
    """The same guest always gets the same number, 0 to 99."""
    code = hashlib.sha256(guest.encode()).hexdigest()
    return int(code, 16) % 100


def version_for(guest):
    return "new" if number_of(guest) < share["new"] else "old"


@asynccontextmanager
async def open_door(app):
    async with httpx.AsyncClient(timeout=60) as app.state.web:
        yield


app = FastAPI(lifespan=open_door)


@app.post("/say")
async def say(request: Request):
    guest = request.cookies["chat"]
    version = version_for(guest)
    reply = await app.state.web.post(
        ROOMS[version] + "/say",
        content=await request.body(),
        headers={
            "Cookie": f"chat={guest}",
            "Content-Type": "application/json",
        },
    )
    seen[version, "answers"] += 1
    seen[version, "sorry"] += SORRY in reply.text
    seen[version, "not 200"] += reply.status_code != 200
    return Response(reply.content, media_type="text/event-stream")


@app.put("/share/{percent}")
def set_share(percent: int):
    """No new release: only this number changes."""
    share["new"] = percent
    return share


@app.get("/numbers")
def numbers():
    return {f"{v} {what}": n for (v, what), n in seen.items()}
