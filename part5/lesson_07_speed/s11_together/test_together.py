"""Faster is only good when the answers are still the same."""

import asyncio
import time

import psycopg
import pytest
import tools_after as new
import tools_before as old
from db import connect
from hotel import hotel

ASHA = "asha@example.com"


@pytest.fixture(scope="module")
def answers():
    """Both versions of each tool, and a second look."""
    try:
        connect().close()
    except psycopg.OperationalError:
        pytest.skip("start the database first: bash ../pg.sh start")

    async def ask_all():
        async with hotel():
            slow = await old.my_bookings(ASHA)
            fast = await new.my_bookings(ASHA)
            first = await new.cached_look_up("Dogs?")
            start = time.perf_counter()
            again = await new.cached_look_up("Dogs?")
            took = time.perf_counter() - start
            return slow, fast, first, again, took

    return asyncio.run(ask_all())


def test_the_same_bookings_as_before(answers):
    slow, fast, *_ = answers
    assert fast == slow and len(fast) == 4
    assert fast[-1][0] == "2027-01-08"


def test_the_cache_gives_the_same_words_at_once(answers):
    *_, first, again, took = answers
    assert again == first and "10 kg" in again
    assert took < 0.1
