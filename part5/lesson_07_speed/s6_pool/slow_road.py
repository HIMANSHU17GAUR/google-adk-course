"""Plays the network between the program and the database.

On one laptop there is no distance. This little program stands
in the middle, and holds everything back for one millisecond,
in both directions. So each query waits two or more.
"""

import asyncio
from contextlib import asynccontextmanager

from db import ADDRESS

ONE_WAY = 0.001
PORT = 55108
FAR_ADDRESS = ADDRESS.replace("55107", str(PORT))


async def carry(reader, writer):
    while data := await reader.read(65536):
        await asyncio.sleep(ONE_WAY)
        writer.write(data)
    writer.close()


async def visitor(reader, writer):
    back, forth = await asyncio.open_connection(
        "127.0.0.1", 55107
    )
    await asyncio.gather(
        carry(reader, forth), carry(back, writer),
        return_exceptions=True,
    )


@asynccontextmanager
async def slow_road():
    async with await asyncio.start_server(
        visitor, "127.0.0.1", PORT
    ):
        yield FAR_ADDRESS
