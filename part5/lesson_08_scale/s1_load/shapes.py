"""The same test in three shapes. The crowd changes every 5 s.

python shapes.py ramp | steady | spike
"""

import asyncio
import secrets
import sys
import time

import httpx
from load import URL, ask, share

SHAPES = {
    "ramp": [10, 20, 40, 60, 80, 100],
    "steady": [20, 20, 20, 20, 20, 20],
    "spike": [5, 5, 100, 5, 5, 5],
}
SLOT = 5  # seconds


async def guest(web, number, crowd, seen):
    """Talks as long as the crowd is big enough for me."""
    chat = secrets.token_hex(12)
    while number < crowd["size"]:
        took, right = await ask(web, chat)
        seen.append((time.perf_counter(), took, right))


async def main(shape):
    print(f"{shape}, stand-in model")
    print("   time   guests  answers/s     p50     p95  errors")
    crowd, seen, tasks = {"size": 0}, [], {}
    limits = httpx.Limits(max_connections=None)
    async with httpx.AsyncClient(
        base_url=URL, timeout=60, limits=limits
    ) as web:
        for slot, size in enumerate(SHAPES[shape]):
            crowd["size"] = size
            start = time.perf_counter()
            for number in range(size):
                if number not in tasks or tasks[number].done():
                    tasks[number] = asyncio.create_task(
                        guest(web, number, crowd, seen)
                    )
            await asyncio.sleep(SLOT)
            now = [s for s in seen if s[0] > start]
            times = [took for _, took, _ in now] or [0]
            errors = sum(not right for *_, right in now)
            print(
                f"{slot * SLOT:>3}-{slot * SLOT + SLOT:<2} s"
                f"{size:>8}{len(now) / SLOT:>11.1f}"
                f"{share(times, 0.5):>6.1f} s"
                f"{share(times, 0.95):>6.1f} s{errors:>8}",
                flush=True,
            )
        crowd["size"] = 0
        await asyncio.gather(*tasks.values())


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
