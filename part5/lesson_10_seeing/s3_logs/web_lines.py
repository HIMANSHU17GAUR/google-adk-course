"""The web server has its own way to write. Can it use ours?

uvicorn brings its own formatter. With log_config=None it leaves
the logging alone, and its lines go through as_json.py, too.
"""

import asyncio
import contextlib
import io

import as_json
import httpx
import uvicorn

PORT = 18943


async def page(scope, receive, send):
    """The smallest web page: it only says ok."""
    if scope["type"] != "http":
        return
    await send({"type": "http.response.start", "status": 200})
    await send({"type": "http.response.body", "body": b"ok"})


async def one_visit(**settings):
    config = uvicorn.Config(page, port=PORT, **settings)
    server = uvicorn.Server(config)
    work = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.01)
    async with httpx.AsyncClient() as guest:
        await guest.get(f"http://127.0.0.1:{PORT}/")
    server.should_exit = True
    await work


def count(**settings):
    """Starts the page once. How many lines, how many are JSON?"""
    paper = io.StringIO()
    as_json.start(paper)
    with (
        contextlib.redirect_stdout(paper),
        contextlib.redirect_stderr(paper),
    ):
        asyncio.run(one_visit(**settings))
    lines = paper.getvalue().splitlines()
    ours = [x for x in lines if "Uvicorn" in x or "GET /" in x]
    return len(ours), sum(x.startswith("{") for x in ours)


if __name__ == "__main__":
    # ours comes first: the other way changes the logging for good
    ours, usual = count(log_config=None), count()
    print(f"{'the web server':<18}{'lines':>5}{'JSON':>6}")
    print(f"{'as it comes':<18}{usual[0]:>5}{usual[1]:>6}")
    print(f"{'log_config=None':<18}{ours[0]:>5}{ours[1]:>6}")
