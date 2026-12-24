"""One reader is enough, and no hotel waits for the other one."""

import asyncio

from stampede import Everybody, OldCopy, OneReads, rush
from two_hotels import evening


def test_a_simple_cache_lets_everybody_read():
    assert asyncio.run(rush(Everybody))[0] == 100


def test_one_guest_reads_for_all():
    assert asyncio.run(rush(OneReads))[0] == 1
    assert asyncio.run(rush(OldCopy))[0] == 1


def test_seaview_does_not_wait_for_garden():
    desk = asyncio.run(evening(7))
    assert desk.refused == 0  # no single guest is noisy
    assert max(desk.waits["seaview"]) < 1
    assert max(desk.waits["garden"]) > 10
