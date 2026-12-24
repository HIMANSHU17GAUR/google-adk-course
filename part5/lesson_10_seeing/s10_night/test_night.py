"""The solution of the exercise, as a test."""

import ask
import night
import pytest


@pytest.fixture(scope="module")
def errors():
    night.save()
    lines = ask.search(night.FILE, ["severity=ERROR"])
    return [line for line in lines if "tool" in line]


def test_since_when(errors):
    assert min(line["minute"] for line in errors) >= "23:10"


def test_what_and_where(errors):
    pairs = {(line["tool"], line["hotel"]) for line in errors}
    assert pairs == {("booking", "garden")}


def test_why(errors):
    assert {line["error"] for line in errors} == {night.TIMEOUT}


def test_who_else_was_there(errors):
    jobs = ask.search(night.FILE, ["service=jobs"])
    start, end = (
        line["minute"]
        for line in jobs
        if "garden" in line["message"]
    )
    assert start <= errors[0]["minute"] <= errors[-1]["minute"]
    assert errors[-1]["minute"] <= end


def test_after_the_job_all_is_well():
    late = ["tool=booking", "hotel=garden", "minute>=23:40"]
    found = ask.search(night.FILE, late)
    assert found and all(x["outcome"] == "ok" for x in found)
