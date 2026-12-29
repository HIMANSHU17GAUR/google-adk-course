"""A bank for this lesson. Sometimes the line breaks, like in real life."""

import asyncio
import time

BOOK: list[tuple[str, float]] = []      # every payment that has really happened
TRIES: list[float] = []                 # when somebody called the bank
BROKEN = {"calls": 0}                   # so many calls will fail


async def transfer(number: str, euros: float) -> str:
    TRIES.append(time.perf_counter())
    await asyncio.sleep(0.2)
    if BROKEN["calls"] > 0:
        BROKEN["calls"] -= 1
        raise ConnectionError("The bank doesn't answer.")
    if number not in [paid for paid, _ in BOOK]:        # the bank knows the number, so it never pays twice
        BOOK.append((number, euros))
    return f"Paid: {euros:.2f} euros for invoice {number}."
