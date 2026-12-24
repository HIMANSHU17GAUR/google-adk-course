"""python -m pytest -q"""

import asyncio

import broken
import pytest
import share
import two_books


def test_the_saved_chat_does_not_know_the_helper():
    assert asyncio.run(two_books.main()) == (3, 2)


def test_only_the_careful_meter_lets_the_guest_go_on():
    plain = asyncio.run(broken.ask(broken.Meter()))
    careful = asyncio.run(broken.ask(broken.CarefulMeter()))
    assert "error" in plain
    assert careful == "the guest gets her answer"


@pytest.mark.parametrize("way", share.WAYS)
def test_nothing_is_lost_when_we_share(way):
    whole = share.SHARED + sum(share.model.values())
    assert sum(share.shares(way).values()) == pytest.approx(whole)
