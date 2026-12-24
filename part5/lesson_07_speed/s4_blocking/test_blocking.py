"""No tool of ours may stop the others for a long time."""

import asyncio

import partner
import pytest
from ten_guests import evening, guest, slow_desk


@pytest.fixture(autouse=True)
def warm_and_short(monkeypatch):
    """The very first answer loads parts of ADK: not counted."""
    monkeypatch.setattr(partner, "SECONDS", 1)
    asyncio.run(guest(slow_desk(partner.waits)))


@pytest.mark.parametrize(
    "tool", [partner.waits, partner.in_a_thread]
)
def test_the_others_are_served(tool):
    *_, silence = asyncio.run(evening(tool))
    assert silence < 0.5


def test_our_check_finds_the_bad_tool():
    *_, silence = asyncio.run(evening(partner.blocks))
    assert silence >= 1
