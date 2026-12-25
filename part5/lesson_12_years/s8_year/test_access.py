from datetime import timedelta

from access import DOORS, TODAY, UNUSED, finding

LONG_AGO = TODAY - timedelta(days=UNUSED + 1)


def test_who_left_is_found_first():
    assert finding("kiran", "Editor", LONG_AGO).startswith("HAS")


def test_a_big_role_is_found_also_if_used_today():
    assert finding("nisha", "Owner", TODAY).startswith("TOO MUCH")


def test_a_forgotten_program_is_found():
    assert finding("old-test", "x", LONG_AGO).startswith("UNUSED")


def test_the_front_desk_of_today_is_fine():
    assert finding(*DOORS[0]) == "ok"
