"""The new version is bad. How fast are we back?

bash run.sh        it starts the servers of s5_split first
"""

import asyncio
import os
import random
import signal
import subprocess
import sys
from statistics import median
from time import perf_counter

import httpx

SPLIT = "../s5_split"  # the servers, the door and the guests
sys.path.insert(0, SPLIT)
from guests import DOOR, book, names  # noqa: E402

OLD = "http://127.0.0.1:8111/version"
random.seed(1)


async def keep_booking(web, log, stop):
    """One place in the hotel: guest after guest."""
    for name in names(1000, seed=random.random()):
        if stop.is_set():
            return
        good = await book(web, random.random(), name)
        log.append((perf_counter(), good))


async def turn(web):
    """The old version still runs. Only a number changes."""
    await web.put("/share/0")


async def start_again(web):
    """The old version was thrown away. Start it, then turn."""
    command = (
        "-m uvicorn server:app --log-level error --port 8111"
    )
    subprocess.Popen(
        [sys.executable, *command.split()],
        cwd=SPLIT,
        env={**os.environ, "VERSION": "1"},
    )
    while True:
        try:
            await web.get(OLD)
            return await turn(web)
        except httpx.HTTPError:
            await asyncio.sleep(0.05)


async def one_round(web, way):
    """20 guests at a time. After 2 seconds we decide: back!"""
    await web.put("/share/100")
    log, stop = [], asyncio.Event()
    places = [keep_booking(web, log, stop) for _ in range(20)]
    crowd = asyncio.gather(*places)
    await asyncio.sleep(2)
    if way is start_again:
        process = (await web.get(OLD)).json()["process"]
        os.kill(process, signal.SIGKILL)
    start = perf_counter()
    await way(web)
    seconds = perf_counter() - start
    await asyncio.sleep(1)
    stop.set()
    await crowd
    errors = [at - start for at, good in log if not good]
    return seconds, sum(at > 0 for at in errors)


async def main():
    print("20 guests at a time, stand-in model")
    print(
        "3 rounds each              the way back   later errors"
    )
    async with httpx.AsyncClient(
        base_url=DOOR, timeout=60
    ) as web:
        for text, way in (
            ("turn the traffic", turn),
            ("start it again, then turn", start_again),
        ):
            rounds = [await one_round(web, way) for _ in range(3)]
            seconds, errors = zip(*rounds)
            middle = f"{median(seconds) * 1000:,.0f} ms"
            print(f"{text:<27}{middle:>12}   ", end="")
            print(", ".join(str(n) for n in errors))
    process = httpx.get(OLD, trust_env=False).json()["process"]
    os.kill(process, signal.SIGTERM)  # the one that we started


if __name__ == "__main__":
    asyncio.run(main())
