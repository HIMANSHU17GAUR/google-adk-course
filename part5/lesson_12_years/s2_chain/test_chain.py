import pytest
from chain import chain, either


def test_a_chain_is_weaker_than_its_weakest_part():
    assert chain(0.999, 0.95, 0.999) < 0.95


def test_two_in_parallel_are_stronger_than_the_best():
    assert either(0.999, 0.95) > 0.999


def test_the_numbers_on_the_slide():
    assert chain(*[0.999] * 5) == pytest.approx(0.99501, abs=1e-5)
    assert either(0.999, 0.999) == pytest.approx(0.999999)
