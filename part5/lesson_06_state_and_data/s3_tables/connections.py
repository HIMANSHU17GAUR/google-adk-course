"""40 guests write at once. How many connections are open?

python connections.py
No model. We ask PostgreSQL itself, again and again.
The first 40 guests open the connections. We time the next ones:
three groups in each round, three rounds, the middle one.
"""

import asyncio
from statistics import median
from time import perf_counter, process_time

import psycopg
from google.adk.events import Event
from google.adk.sessions import DatabaseSessionService

from pg import fresh, url

OPEN = """SELECT count(*) FROM pg_stat_activity
WHERE datname = 's3pool' AND pid <> pg_backend_pid()"""
SIZES = {
    "default: 5, and 10 more": {},
    "pool_size=2": {"pool_size": 2, "max_overflow": 0},
    "pool_size=40": {"pool_size": 40, "max_overflow": 0},
}


async def guest(chats, name):
    """One new chat, and five lines."""
    chat = await chats.create_session(
        app_name="staydesk", user_id=name
    )
    for _ in range(5):
        await chats.append_event(chat, Event(author="user"))


async def forty(chats, name):
    """40 guests at the same time."""
    guests = [guest(chats, f"{name}-{n}") for n in range(40)]
    await asyncio.gather(*guests)


async def watch(counts):
    """Writes down how many connections are open."""
    async with await psycopg.AsyncConnection.connect(
        url("s3pool"), autocommit=True
    ) as db:
        while True:
            row = await (await db.execute(OPEN)).fetchone()
            counts.append(row[0])
            await asyncio.sleep(0.01)


async def evening(**options):
    """Four groups of guests, with one session service."""
    fresh("s3pool")
    place = url("s3pool", "+asyncpg")
    chats = DatabaseSessionService(place, **options)
    await chats.prepare_tables()
    counts = []
    watcher = asyncio.create_task(watch(counts))
    await forty(chats, "early")  # they open the connections
    times = []
    for name in ("a", "b", "c"):
        start, worked = perf_counter(), process_time()
        await forty(chats, name)
        ms = (perf_counter() - start) * 1000
        times.append((ms, (process_time() - worked) * 1000))
    await asyncio.sleep(0.1)
    watcher.cancel()
    await chats.close()
    return max(counts), counts[-1], *sorted(times)[1]


async def main():
    with psycopg.connect(url("postgres")) as db:
        limit = db.execute("SHOW max_connections").fetchone()[0]
    print("PostgreSQL allows", limit, "connections in all")
    rounds = {title: [] for title in SIZES}
    for _ in range(3):  # each size once, and that three times
        for title, options in SIZES.items():
            rounds[title].append(await evening(**options))
    print(
        f"{'one server, 40 guests':26}  most  kept after"
        "  all done  Python worked"
    )
    for title, results in rounds.items():
        most, kept, ms, python = map(median, zip(*results))
        print(
            f"{title:26}{most:6}{kept:12}"
            f"{ms:7.0f} ms{python:12.0f} ms"
        )


asyncio.run(main())
