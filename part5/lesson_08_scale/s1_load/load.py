"""Many guests at once: how many answers, and how long?

python load.py 1 5 20 50 100
"""

import asyncio
import secrets
import sys
import time

import httpx
from robot import QUESTION

URL = "http://127.0.0.1:8088"
EACH = 2  # every guest asks two questions, one by one


async def ask(web, chat):
    """Seconds until the full answer. Is the price in it?"""
    start = time.perf_counter()
    try:
        reply = await web.post(
            "/say",
            json={"text": QUESTION},
            headers={"Cookie": f"chat={chat}"},
        )
        right = "8,400" in reply.text
    except httpx.HTTPError:
        right = False
    return time.perf_counter() - start, right


async def guest(web):
    chat = secrets.token_hex(12)
    return [await ask(web, chat) for _ in range(EACH)]


def share(times, part):
    """share(times, 0.95): 95 of 100 guests waited less."""
    return sorted(times)[int(part * (len(times) - 1))]


async def crowd(web, guests):
    """All guests start together. Returns answers and seconds."""
    start = time.perf_counter()
    chats = [guest(web) for _ in range(guests)]
    many = await asyncio.gather(*chats)
    return sum(many, []), time.perf_counter() - start


async def main():
    print("Load test, stand-in model")
    print("guests  answers/s     p50     p95  errors")
    limits = httpx.Limits(max_connections=None)
    async with httpx.AsyncClient(
        base_url=URL, timeout=60, limits=limits
    ) as web:
        for guests in map(int, sys.argv[1:]):
            answers, seconds = await crowd(web, guests)
            times = [took for took, _ in answers]
            errors = sum(not right for _, right in answers)
            print(
                f"{guests:>6}{len(answers) / seconds:>11.1f}"
                f"{share(times, 0.5):>6.1f} s"
                f"{share(times, 0.95):>6.1f} s{errors:>8}",
                flush=True,
            )


if __name__ == "__main__":
    asyncio.run(main())
