"""A waiting line with a limit: serve, wait, or refuse."""

import asyncio
from contextlib import asynccontextmanager


class LineFull(Exception):
    """No chair is free. Say it now, not after a minute."""


class Line:
    def __init__(self, places=10, chairs=20):
        self.places = asyncio.Semaphore(places)
        self.chairs = chairs  # so many guests may wait
        self.waiting = 0

    @asynccontextmanager
    async def place(self):
        """Use it with `async with line.place():`"""
        if self.places.locked():  # nobody can start now
            if self.waiting >= self.chairs:
                raise LineFull
        self.waiting += 1
        try:
            await self.places.acquire()
        finally:
            self.waiting -= 1
        try:
            yield
        finally:
            self.places.release()  # the next one, please
