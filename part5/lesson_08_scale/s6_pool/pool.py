"""60 guests at once, a database with 20 connections."""

import asyncio
import os
import time

import psycopg
from psycopg_pool import AsyncConnectionPool

DB = os.getenv(
    "DB",
    "host=127.0.0.1 port=55808 dbname=staydesk user=staydesk",
)
GUESTS = 60
QUESTION = "SELECT pg_sleep(0.1)"  # a question of 0.1 s


async def own_connection():
    """Every guest opens a new line to the database."""
    db = await psycopg.AsyncConnection.connect(DB)
    async with db:
        await db.execute(QUESTION)


def from_the_pool(pool):
    async def guest():
        async with pool.connection() as db:  # or wait for one
            await db.execute(QUESTION)

    return guest


async def rush(guest):
    """Refused guests, and the seconds until all are done."""
    start = time.perf_counter()
    ends = await asyncio.gather(
        *(guest() for _ in range(GUESTS)), return_exceptions=True
    )
    problems = [e for e in ends if isinstance(e, Exception)]
    return len(problems), time.perf_counter() - start, problems


def show(name, runs):
    refused, took, _ = sorted(runs, key=lambda r: r[1])[1]
    print(
        f"{name:<22}{GUESTS - refused:>8}{refused:>10}"
        f"{took:>8.2f} s",
        flush=True,
    )


async def main():
    print("60 guests at once, max_connections = 20")
    print("connections           answered   refused  all done")
    runs = []
    for _ in range(3):
        runs.append(await rush(own_connection))
        await asyncio.sleep(0.5)  # the old ones are closed now
    show("one for each guest", runs)
    for size in (5, 10, 15):
        async with AsyncConnectionPool(
            DB, min_size=size, max_size=size, open=False
        ) as pool:
            await pool.wait()
            guest = from_the_pool(pool)
            show(
                f"a pool of {size}",
                [await rush(guest) for _ in "123"],
            )
    print("the error:")
    print(" ", str(runs[0][2][-1]).split("FATAL:")[-1].strip())


if __name__ == "__main__":
    asyncio.run(main())
