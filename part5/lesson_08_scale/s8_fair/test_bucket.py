"""The promises of the bucket. We move the clock ourselves."""

from bucket import Buckets


def story():
    clock = {"now": 0.0}
    return clock, Buckets(5, 0.5, clock=lambda: clock["now"])


def test_five_at_once_and_not_six():
    _, buckets = story()
    answers = [buckets.allow("asha") for _ in range(6)]
    assert answers == [True] * 5 + [False]


def test_a_new_token_after_two_seconds():
    clock, buckets = story()
    while buckets.allow("asha"):
        pass
    clock["now"] = 1.9
    assert not buckets.allow("asha")
    clock["now"] = 2.0
    assert buckets.allow("asha")


def test_a_long_break_does_not_give_more_than_five():
    clock, buckets = story()
    buckets.allow("asha")
    clock["now"] = 3600
    assert sum(buckets.allow("asha") for _ in range(20)) == 5


def test_guests_do_not_share():
    _, buckets = story()
    while buckets.allow("robot"):
        pass
    assert buckets.allow("asha")
