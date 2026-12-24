"""Every way must count right. It needs: bash ../pg.sh start"""

import asyncio

import pytest
from hot_row import (
    DB,
    GUESTS,
    TABLES,
    long_one,
    own_row,
    short_one,
)
from psycopg_pool import AsyncConnectionPool


async def sell(book, question):
    async with AsyncConnectionPool(
        DB, min_size=10, open=False
    ) as pool:
        async with pool.connection() as db:
            await db.execute(TABLES.read_text())
        await asyncio.gather(*(book(pool) for _ in range(GUESTS)))
        async with pool.connection() as db:
            return (
                await (await db.execute(question)).fetchone()
            )[0]


@pytest.mark.parametrize("book", [long_one, short_one])
def test_no_sale_is_lost(book):
    question = "SELECT sold FROM today WHERE hotel = 'seaview'"
    assert asyncio.run(sell(book, question)) == GUESTS


def test_the_notes_give_the_same_number():
    question = (
        "SELECT count(*) FROM sales WHERE hotel = 'seaview'"
    )
    assert asyncio.run(sell(own_row, question)) == GUESTS
