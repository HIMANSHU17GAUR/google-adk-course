"""Needs the private PostgreSQL: bash ../pg.sh start"""

import psycopg
import pytest
from db import ADDRESS
from pool import from_the_pool, open_pool
from pool_size import together


@pytest.fixture
def pool():
    try:
        psycopg.connect(ADDRESS).close()
    except psycopg.OperationalError:
        pytest.skip("start the database first: bash ../pg.sh start")
    with open_pool(ADDRESS, 2) as pool:
        yield pool


def test_the_same_two_doors_serve_everybody(pool):
    pool.wait()
    for _ in range(30):
        from_the_pool(pool)
    assert pool.get_stats()["connections_num"] == 2


def test_an_impatient_guest_gets_an_error_not_a_hang(pool):
    assert None in together(1, patience=0.1)
