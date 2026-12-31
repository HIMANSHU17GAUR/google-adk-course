"""One door for all copies, like the front of Cloud Run: python -m scripts.door 8080 8081 8082 8083"""

import asyncio
import contextlib
import itertools
import sys

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response

door, copies = int(sys.argv[1]), [f"http://localhost:{port}" for port in sys.argv[2:]]
alive, turn = set(copies), itertools.cycle(copies)
web = httpx.AsyncClient(timeout=60)


async def look():
    while True:  # every second: who is still alive?
        for copy in copies:
            try:
                ok = (await web.get(copy + "/health", timeout=1)).status_code == 200
            except httpx.HTTPError:
                ok = False
            if ok != (copy in alive):
                print(copy, "is back" if ok else "doesn't answer. No more guests for it.", flush=True)
                (alive.add if ok else alive.discard)(copy)
        await asyncio.sleep(1)


@contextlib.asynccontextmanager
async def life(_):
    task = asyncio.create_task(look())
    yield
    task.cancel()


app = FastAPI(lifespan=life)


@app.api_route("/{path:path}", methods=["GET", "POST"])
async def pass_on(path: str, request: Request):
    for copy in itertools.islice(turn, len(copies)):
        if copy in alive:
            head = {k: v for k, v in request.headers.items() if k in ("content-type", "x-test-user")}
            try:
                r = await web.request(request.method, f"{copy}/{path}", content=await request.body(), headers=head)
            except httpx.ConnectError:  # it never got the question, so the next one can take it
                continue
            except httpx.HTTPError:  # it died in the middle. We don't send the question a second time!
                return Response('{"detail":"please ask again"}', 502, media_type="application/json")
            return Response(r.content, r.status_code, media_type="application/json")
    return Response('{"detail":"nobody is here"}', 503, media_type="application/json")


uvicorn.run(app, port=door, log_level="error")
