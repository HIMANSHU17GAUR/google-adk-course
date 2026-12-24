"""50 guests book. Each booking changes one and the same row."""

import asyncio
import os
import time
from pathlib import Path

from psycopg_pool import AsyncConnectionPool

DB = os.getenv(
    "DB",
    "host=127.0.0.1 port=55808 dbname=staydesk user=staydesk",
)
TABLES = Path(__file__).parent / "today.sql"
GUESTS = 50
COUNT = "UPDATE today SET sold = sold + 1 WHERE hotel = 'seaview'"
NOTE = "INSERT INTO sales (hotel) VALUES ('seaview')"


async def send_email():
    """Something slow, which is not the database."""
    await asyncio.sleep(0.1)


async def long_one(pool):
    """The row is locked while we send the email."""
    async with pool.connection() as db, db.transaction():
        await db.execute(COUNT)
        await send_email()


async def short_one(pool):
    """The row is locked only for a moment."""
    async with pool.connection() as db, db.transaction():
        await db.execute(COUNT)
    await send_email()


async def own_row(pool):
    """No shared row at all: we count the notes later."""
    async with pool.connection() as db, db.transaction():
        await db.execute(NOTE)
    await send_email()


async def reader(pool):
    """Another guest, who only wants to see a price."""
    await asyncio.sleep(0.02)
    start = time.perf_counter()
    async with pool.connection() as db:
        await db.execute("SELECT sold FROM today")
    return time.perf_counter() - start


async def rush(pool, book):
    start = time.perf_counter()
    jobs = (book(pool) for _ in range(GUESTS))
    waited, *_ = await asyncio.gather(reader(pool), *jobs)
    return time.perf_counter() - start, waited


async def main():
    print(f"{GUESTS} bookings at once, a pool of 10")
    print("the transaction          all done   a reader waits")
    async with AsyncConnectionPool(
        DB, min_size=10, open=False
    ) as pool:
        async with pool.connection() as db:
            await db.execute(TABLES.read_text())
        for name, book in {
            "long, with the email": long_one,
            "short, then the email": short_one,
            "a new row for each one": own_row,
        }.items():
            runs = [await rush(pool, book) for _ in range(3)]
            took, waited = sorted(runs)[1]  # the middle one
            print(f"{name:<24}{took:>7.2f} s{waited:>14.2f} s")


if __name__ == "__main__":
    asyncio.run(main())
