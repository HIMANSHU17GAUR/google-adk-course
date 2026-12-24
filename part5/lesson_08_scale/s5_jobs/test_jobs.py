"""The promises of the queue. It needs: bash ../pg.sh start"""

import jobs
import pytest


@pytest.fixture
def db():
    with jobs.connect() as db:
        jobs.fresh(db)
        yield db


def wait_is_over(db):
    db.execute("UPDATE jobs SET free_at = now()")


def test_two_workers_never_get_the_same_job(db):
    jobs.put(db, "SD-1001")
    jobs.put(db, "SD-1002")
    with jobs.connect() as other:
        assert jobs.take(db)[1] == "SD-1001"
        assert jobs.take(other)[1] == "SD-1002"
        assert jobs.take(db) is None


def test_the_job_of_a_dead_worker_comes_back(db):
    jobs.put(db, "SD-1001")
    jobs.take(db)  # this worker never says "done"
    wait_is_over(db)
    assert jobs.take(db) == (1, "SD-1001", 2)


def test_one_booking_gets_one_letter(db):
    jobs.put(db, "SD-1001")
    jobs.put(db, "SD-1001")
    first, second = jobs.take(db), jobs.take(db)
    assert jobs.done(db, first, "A") is True
    assert jobs.done(db, second, "B") is False


def test_after_three_tries_a_job_is_buried(db):
    jobs.put(db, "SD-9999")
    for _ in range(3):
        assert jobs.bury(db) == []
        jobs.failed(db, jobs.take(db), "no such booking")
        wait_is_over(db)
    assert jobs.bury(db) == [(1, "SD-9999")]
    assert jobs.take(db) is None
