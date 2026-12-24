"""Opens and closes everything that our desks need."""

import asyncio
import threading
from contextlib import asynccontextmanager

import tools_after
from db import connect
from slow_road import slow_road


def road_in_the_background():
    """The pretend network gets its own thread. Otherwise a
    blocking tool would also stop the network."""
    ready = threading.Event()

    async def serve():
        async with slow_road():
            ready.set()
            await asyncio.Event().wait()  # until the program ends

    threading.Thread(
        target=asyncio.run, args=[serve()], daemon=True
    ).start()
    ready.wait()


def index(wanted):
    with connect() as db:
        db.execute("DROP INDEX IF EXISTS by_guest")
        if wanted:
            db.execute(tools_after.INDEX)


@asynccontextmanager
async def hotel():
    road_in_the_background()
    async with tools_after.pool:
        await tools_after.pool.wait()
        yield
