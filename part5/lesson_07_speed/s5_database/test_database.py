"""Needs the private PostgreSQL: bash ../pg.sh start"""

import psycopg
import pytest
from db import connect
from index import MAKE, SEARCH
from n_plus_one import DAY, many_queries, one_join


@pytest.fixture
def db():
    try:
        with connect() as db:
            yield db
    except psycopg.OperationalError:
        pytest.skip("start the database first: bash ../pg.sh start")


def test_the_join_gives_the_same_list(db):
    _, slow = many_queries(db, DAY)
    _, fast = one_join(db, DAY)
    assert fast == slow and len(fast) > 50


def test_the_search_for_a_guest_uses_the_index(db):
    db.execute(MAKE.replace("INDEX", "INDEX IF NOT EXISTS"))
    plan = db.execute("EXPLAIN " + SEARCH, [777]).fetchall()
    assert "Index Scan using by_guest" in str(plan)
