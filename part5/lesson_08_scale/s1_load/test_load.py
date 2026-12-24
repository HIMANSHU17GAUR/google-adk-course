"""Can we trust the load tester? No server, no model."""

import asyncio

import httpx
from load import ask, share


def test_p50_and_p95():
    times = [1.0] * 94 + [9.0] * 6
    assert share(times, 0.5) == 1.0
    assert share(times, 0.95) == 9.0  # the average is only 1.5


def answer_with(text):
    async def one():
        door = httpx.MockTransport(
            lambda _: httpx.Response(200, text=text)
        )
        async with httpx.AsyncClient(
            transport=door, base_url="http://staydesk"
        ) as web:
            return await ask(web, "chat1")

    return asyncio.run(one())


def test_a_right_answer_has_the_price():
    assert answer_with("It costs 8,400 rupees.")[1] is True


def test_a_fast_and_empty_answer_is_an_error():
    assert answer_with("Sorry, something went wrong.")[1] is False
