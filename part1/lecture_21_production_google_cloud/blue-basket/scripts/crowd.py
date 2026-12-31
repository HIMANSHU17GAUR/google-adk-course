"""Many people at once: python -m scripts.crowd http://localhost:8080 20"""

import asyncio
import sys
import time
from collections import Counter

import httpx

QUESTIONS = [
    "How is the payments service?",
    "Where is order A-1001?",
    "How many days of leave do I have?",
    "What may a hotel cost?",
]


async def main(url: str, people: int):
    async with httpx.AsyncClient(timeout=90, limits=httpx.Limits(max_connections=people)) as web:

        async def one(i):
            start = time.perf_counter()
            body = {"text": QUESTIONS[i % len(QUESTIONS)], "chat": f"crowd-{i}"}
            person = {"x-test-user": f"person{i}@bluebasket.example"}
            try:
                r = await web.post(f"{url}/ask", json=body, headers=person)
                good, copy = r.status_code == 200, r.json().get("copy", "?") if r.status_code == 200 else r.status_code
            except httpx.HTTPError as e:
                good, copy = False, type(e).__name__
            return time.perf_counter() - start, good, copy

        rows = await asyncio.gather(*(one(i) for i in range(people)))
    times = sorted(r[0] for r in rows)
    print(f"{sum(r[1] for r in rows)} of {people} got an answer")
    print(f"middle {times[people // 2]:.1f} s, slowest {times[-1]:.1f} s")
    print("answered by:", dict(Counter(r[2] for r in rows)))


asyncio.run(main(sys.argv[1], int(sys.argv[2])))
