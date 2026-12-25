from datetime import date

from jobs import JOBS
from year import jobs_of


def test_every_job_has_an_owner_and_a_proof():
    assert all(who and proof for *_, who, proof in JOBS)


def test_no_month_is_empty_or_too_full():
    for month in range(1, 13):
        minutes = sum(job[2] for job in jobs_of(month))
        assert 60 <= minutes <= 8 * 60


def test_the_new_model_is_ready_before_the_old_one_goes():
    months = next(j[1] for j in JOBS if j[0] == "NEW MODEL")
    assert date(2027, max(months), 30) < date(2027, 5, 19)
