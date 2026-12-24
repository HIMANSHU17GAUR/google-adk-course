"""Little's law: guests inside = guests per second x seconds.

We calculate the number, and the server counts it. Same?
"""

import asyncio
import random
import secrets
import time

import httpx
from load import URL, ask

WARM_UP, MEASURE = 4, 7  # seconds


async def doorbell(web, rate, came, until):
    """Guests come at random moments, `rate` in one second."""
    async with asyncio.TaskGroup() as guests:
        while time.perf_counter() < until:
            chat = secrets.token_hex(12)
            task = guests.create_task(ask(web, chat))
            came.append((time.perf_counter(), task))
            await asyncio.sleep(random.expovariate(rate))


async def one_line(web, rate):
    start, came, inside = time.perf_counter(), [], []
    warm = start + WARM_UP
    end = warm + MEASURE
    bell = asyncio.create_task(doorbell(web, rate, came, end))
    while time.perf_counter() < end:
        await asyncio.sleep(0.1)
        if time.perf_counter() > warm:  # ask the server itself
            inside.append((await web.get("/inside")).json())
    await bell
    times = [t.result()[0] for at, t in came if at > warm]
    per_second = len(times) / MEASURE
    seconds = sum(times) / len(times)
    print(
        f"{per_second:>12.2f}{seconds:>13.2f}"
        f"{per_second * seconds:>15.1f}"
        f"{sum(inside) / len(inside):>11.1f}",
        flush=True,
    )


async def main():
    print("Little's law, stand-in model")
    print("    guests/s  x   seconds  =  calculated    counted")
    limits = httpx.Limits(max_connections=None)
    async with httpx.AsyncClient(
        base_url=URL, timeout=60, limits=limits
    ) as web:
        for rate in (2, 5, 10, 20):
            await one_line(web, rate)


if __name__ == "__main__":
    asyncio.run(main())
