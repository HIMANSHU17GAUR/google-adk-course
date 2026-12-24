"""The calculation behind an A/B test. No server."""

from which_is_better import guests_needed, looks_better


def test_a_small_difference_needs_many_guests():
    assert guests_needed(0.30, 0.45) == 160
    assert guests_needed(0.30, 0.33) > 20 * 160


def test_luck_gets_smaller_with_more_guests():
    few = looks_better(100, tests=500)
    many = looks_better(1000, tests=500)
    assert many < 0.1 < 0.3 < few
