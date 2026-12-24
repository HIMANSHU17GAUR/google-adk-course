import pytest
from cache import TimedCache
from questions import clean


@pytest.fixture
def clock():
    return [0]


@pytest.fixture
def cache(clock):
    return TimedCache(60, clock=lambda: clock[0])


def test_the_second_guest_gets_the_kept_answer(cache):
    assert cache.get("pets", lambda: "10 kg") == "10 kg"
    assert cache.get("pets", lambda: "never asked") == "10 kg"
    assert (cache.hits, cache.misses) == (1, 1)


def test_after_the_limit_we_ask_again(cache, clock):
    cache.get("breakfast", lambda: "until 10:30")
    clock[0] = 60
    assert cache.get("breakfast", lambda: "to 11") == "to 11"


def test_forget_shows_a_change_at_once(cache):
    cache.get("breakfast", lambda: "until 10:30")
    cache.forget("breakfast")
    assert cache.get("breakfast", lambda: "to 11") == "to 11"


def test_two_ways_to_write_one_question():
    assert clean("PETS OK?") == clean("pets ok ") == "pets ok"
