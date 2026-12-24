"""The rules of the door and of the canary. No server."""

import re

import guests
from how_many import missed, to_see_one
from many_times import release
from release import what_now
from splitter import number_of, share, version_for


def test_the_same_guest_gets_the_same_version():
    share["new"] = 50
    assert len({version_for("asha") for _ in range(100)}) == 1


def test_who_is_in_stays_in():
    for n in range(1000):
        first = number_of(f"guest-{n}") < 5
        assert not first or number_of(f"guest-{n}") < 50


def test_the_rule_stops_at_two_errors():
    assert what_now(5, 20, 2) == 0
    assert what_now(100, 500, 2) == 0


def test_one_error_means_wait():
    assert what_now(5, 200, 1) == 5


def test_no_error_and_enough_bookings_means_up():
    assert what_now(5, 29, 0) == 5
    assert what_now(5, 30, 0) == 50
    assert what_now(50, 60, 0) == 100


def test_eight_of_a_hundred_guests_have_another_letter():
    crowd = guests.names(1000)
    assert (
        sum(not re.fullmatch("[A-Za-z ]+", n) for n in crowd)
        == 80
    )


def test_the_calculation():
    assert to_see_one(0.08) == 36
    assert missed(0.08, 35) > 0.05 > missed(0.08, 36)


def test_a_very_bad_version_never_leaves_the_first_step():
    assert release(1.0) == ("stopped at 5 %", 2)


def test_a_good_version_is_never_stopped():
    assert "stopped" not in release(0.0)[0]
