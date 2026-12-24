"""Each copy of StayDesk brings its own pool of 10."""

import asyncio
import logging

import psycopg
from pool import DB
from psycopg_pool import AsyncConnectionPool

OWNER = DB.replace("user=staydesk", "user=owner")
COUNT = (
    "SELECT count(*) FROM pg_stat_activity"
    " WHERE usename = 'staydesk'"
)
logging.disable(logging.WARNING)  # the pool logs every refusal


async def open_connections(copies):
    pools = [
        AsyncConnectionPool(
            DB, min_size=10, max_size=10, open=False
        )
        for _ in range(copies)
    ]
    for pool in pools:
        await pool.open()
    await asyncio.sleep(2)
    # The last 3 places are kept for the owner of the database.
    with psycopg.connect(OWNER) as db:
        got = db.execute(COUNT).fetchone()[0]
    refused = sum(
        pool.get_stats().get("connections_errors", 0)
        for pool in pools
    )
    for pool in pools:
        await pool.close()
    return got, refused


async def main():
    print("max_connections = 20, each copy has a pool of 10")
    print("copies   wanted   open now   refused in 2 s")
    for copies in (1, 2, 3):
        got, refused = await open_connections(copies)
        print(
            f"{copies:>6}{copies * 10:>9}{got:>11}{refused:>17}"
        )


if __name__ == "__main__":
    asyncio.run(main())
