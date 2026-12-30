"""A customer who doesn't exist: python -m scripts.heartbeat 3   (three visits, one each 5 seconds)"""

import asyncio
import sys
import time

from scripts.ask import ask


async def visit() -> bool:
    start = time.perf_counter()
    try:
        async with asyncio.timeout(10):
            text = await ask("Where is my order T-502?", "heartbeat", "heartbeat")
        good = "sunflower" in text.lower()
    except Exception as error:
        good, text = False, type(error).__name__
    seconds = time.perf_counter() - start
    print(f"{time.strftime('%H:%M:%S')}  {'ok   ' if good else 'ALARM'} {seconds:4.1f} s  {text[:60]}", flush=True)
    return good


async def main(count: int):
    bad = 0
    for i in range(count):
        bad = 0 if await visit() else bad + 1
        if bad == 2:  # once can be bad luck, twice is a problem
            print("Two times in a row. Now somebody gets a call.")
        await asyncio.sleep(5 if i < count - 1 else 0)


asyncio.run(main(int(sys.argv[1])))
