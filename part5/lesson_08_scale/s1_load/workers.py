"""One worker or two? It depends on what an answer does.

The test starts and stops the server four times.
"""

import asyncio
import os
import subprocess
import sys
import time
from urllib import request

import httpx
from load import URL, crowd, share

GUESTS = 20


def is_there():
    """Does a server answer on our port?"""
    try:
        return bool(request.urlopen(URL + "/inside").read())
    except OSError:  # nobody is there
        return False


def start(workers, work):
    if is_there():
        sys.exit("Please stop the server in window 1 first.")
    env = {**os.environ, "WORK": str(work)}
    server = subprocess.Popen(
        ["bash", "start.sh", str(workers)],
        env=env,
        stderr=subprocess.DEVNULL,
    )
    while not is_there():
        if server.poll() is not None:
            sys.exit("No server. Look why: bash start.sh 1")
        time.sleep(0.2)
    return server


async def measure():
    limits = httpx.Limits(max_connections=None)
    async with httpx.AsyncClient(
        base_url=URL, timeout=60, limits=limits
    ) as web:
        answers, seconds = await crowd(web, GUESTS)
    times = [took for took, _ in answers]
    return len(answers) / seconds, share(times, 0.5)


def main():
    print(f"{GUESTS} guests at once, stand-in model")
    print("one answer            workers  answers/s     p50")
    for work, name in (
        (0, "only waits"),
        (0.3, "calculates for 0.3 s"),
    ):
        for workers in (1, 2):
            server = start(workers, work)
            rate, middle = asyncio.run(measure())
            server.terminate()
            server.wait()
            print(
                f"{name:<22}{workers:>7}{rate:>11.1f}"
                f"{middle:>6.1f} s",
                flush=True,
            )


if __name__ == "__main__":
    main()
