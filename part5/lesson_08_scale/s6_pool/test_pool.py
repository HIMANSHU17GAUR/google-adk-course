"""With a pool nobody is refused. It needs: bash ../pg.sh start"""

import asyncio

from pool import DB, from_the_pool, own_connection, rush
from psycopg_pool import AsyncConnectionPool


def test_too_many_connections_are_refused():
    refused, _, _ = asyncio.run(rush(own_connection))
    assert refused > 0


def test_a_small_pool_serves_everybody():
    async def story():
        async with AsyncConnectionPool(
            DB, min_size=5, max_size=5, open=False
        ) as pool:
            return await rush(from_the_pool(pool))

    refused, _, _ = asyncio.run(story())
    assert refused == 0
