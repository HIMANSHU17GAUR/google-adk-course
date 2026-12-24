"""100 guests, 10 places, error 429. How should we retry?

All times here are five times shorter than in real life.
"""

import asyncio
import random
import time

from google.genai import errors
from small_model import SmallModel

GUESTS = 100
TRIES = 5  # the first call and four retries
FIRST = 0.2  # seconds; google-genai starts with 1.0

# How long do we wait after try number 0, 1, 2, 3?
PLANS = {
    "no retry": None,
    "retry at once": lambda n: 0,
    "wait 1, 2, 4, 8": lambda n: FIRST * 2**n,
    "  + a little jitter": lambda n: (
        FIRST * 2**n + random.uniform(0, FIRST)
    ),
    "  + a lot of jitter": lambda n: (
        FIRST * 2**n + random.uniform(0, FIRST * 8)
    ),
    # Longer waits, but no jitter. Is more time enough?
    "wait 2, 4, 8, 16": lambda n: FIRST * 2 ** (n + 1),
}


async def guest(model, plan):
    """True when the guest got an answer."""
    for n in range(TRIES):
        try:
            async for _ in model.generate_content_async(None):
                return True
        except errors.ClientError:  # 429
            if plan is None or n == TRIES - 1:
                return False
            await asyncio.sleep(plan(n))


async def rush(plan):
    model, start = SmallModel(), time.perf_counter()
    happy = await asyncio.gather(
        *(guest(model, plan) for _ in range(GUESTS))
    )
    took = time.perf_counter() - start
    return sum(happy), model.calls, took


async def main():
    print("100 guests, stand-in model with 10 places")
    print("plan                  got an answer   calls    time")
    for name, plan in PLANS.items():
        runs = [await rush(plan) for _ in range(3)]
        happy, calls, took = sorted(runs)[1]  # the middle one
        print(
            f"{name:<22}{happy:>6} of 100{calls:>8}"
            f"{took:>6.1f} s",
            flush=True,
        )


if __name__ == "__main__":
    asyncio.run(main())
