"""The promises of the line, checked at the door."""

import asyncio
from collections import Counter

import door
import httpx
import pytest
from line import Line, LineFull


async def knock(guests):
    """So many guests at once, and an empty house before."""
    door.line = Line(places=10, chairs=20)
    way = httpx.ASGITransport(door.app)
    async with httpx.AsyncClient(
        transport=way, base_url="http://staydesk"
    ) as web:
        asks = [
            web.post("/say", json={"text": "Hi"})
            for _ in range(guests)
        ]
        return await asyncio.gather(*asks)


def test_10_places_20_chairs_10_polite_no():
    replies = asyncio.run(knock(40))
    codes = Counter(reply.status_code for reply in replies)
    assert codes == {200: 30, 503: 10}


def test_the_no_says_when_to_come_back():
    refused = asyncio.run(knock(31))[-1]
    assert refused.headers["Retry-After"] == "10"
    assert "try again" in refused.json()["detail"]


def test_a_guest_who_leaves_gives_the_place_back():
    async def story():
        line = Line(places=1, chairs=0)
        with pytest.raises(RuntimeError):
            async with line.place():
                raise RuntimeError("the guest closed the page")
        async with line.place():  # the next one can start
            with pytest.raises(LineFull):
                async with line.place():
                    pass

    asyncio.run(story())
