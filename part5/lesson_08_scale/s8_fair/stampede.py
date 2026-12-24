"""A copy in the cache is too old. 100 guests ask at once."""

import asyncio
import statistics
import time


class Database:
    """A stand-in: a pool of 5 lines, 0.1 s for the rules."""

    def __init__(self):
        self.lines = asyncio.Semaphore(5)
        self.reads = 0

    async def rules(self):
        self.reads += 1
        async with self.lines:
            await asyncio.sleep(0.1)
        return "Breakfast from 7 to 10."


class Everybody:
    """No good copy? Then each guest reads for himself."""

    def __init__(self, read, old=None):
        self.read, self.old = read, old
        self.copy = None  # it has just become too old
        self.lock = asyncio.Lock()

    async def get(self):
        if self.copy is None:
            self.copy = await self.read()
        return self.copy


class OneReads(Everybody):
    """The first guest reads. The others wait for his copy."""

    async def get(self):
        async with self.lock:
            return await super().get()


class OldCopy(OneReads):
    """The first guest reads. The others take the old copy."""

    async def get(self):
        if self.lock.locked():
            return self.old
        return await super().get()


async def rush(kind):
    """How many reads, the middle wait, the longest wait."""
    database = Database()
    cache = kind(database.rules, old="Breakfast from 7 to 10.")

    async def guest():
        start = time.perf_counter()
        await cache.get()
        return time.perf_counter() - start

    guests = (guest() for _ in range(100))
    waits = await asyncio.gather(*guests)
    middle = statistics.median(waits)
    return database.reads, middle, max(waits)


async def main():
    print("100 guests at once, a pool of 5, 0.1 s for a read")
    print("the copy is too old       reads   middle wait   longest")
    for name, kind in (
        ("everybody reads", Everybody),
        ("one reads, all wait", OneReads),
        ("one reads, old copy", OldCopy),
    ):
        reads, middle, longest = await rush(kind)
        print(
            f"{name:<22}{reads:>9}"
            f"{middle:>12.1f} s{longest:>8.1f} s"
        )


if __name__ == "__main__":
    asyncio.run(main())
