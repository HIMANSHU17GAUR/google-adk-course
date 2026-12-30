"""One customer has to wait. And the other five? python -m scripts.queue   (RELEASE=1, then 3)"""

import asyncio
import os
import time

os.environ["SLOW"] = "1"  # today, the delivery partner is always slow

from scripts.ask import ask, runner  # noqa: E402
from watch.meter import Meter  # noqa: E402


async def main():
    run, start = runner(Meter()), time.perf_counter()

    async def one(name, question):
        await ask(question, name, "test", run)
        seconds = time.perf_counter() - start
        print(f"{name:<8}{question:<42}{seconds:>5.1f} s  {'█' * round(seconds * 4)}")

    await asyncio.gather(
        one("Aylin", "Which delivery times are free on Friday?"),
        *(one(name, "Where is my order T-502?") for name in ("Bo", "Carla", "Dev", "Emma", "Finn")),
    )


asyncio.run(main())
