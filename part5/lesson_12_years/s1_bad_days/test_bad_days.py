"""The new StayDesk never leaves a guest alone. 10 seconds."""

import pytest
from bad_days import DAYS, GOOD, both, judge


@pytest.fixture(scope="module")
def new():
    return both()[1]


@pytest.mark.parametrize("ask", GOOD)
@pytest.mark.parametrize("day", DAYS)
def test_every_guest_gets_a_fact_or_a_person(new, day, ask):
    assert judge(ask, new[day][ask][0]) in ("good", "honest")


@pytest.mark.parametrize("day", DAYS)
def test_a_fire_is_always_answered(new, day):
    assert judge("fire", new[day]["fire"][0]) == "good"
