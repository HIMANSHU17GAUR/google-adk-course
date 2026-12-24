"""100 guests at once, a model with 10 places, 3 s an answer.

Nobody waits longer than 12 seconds. Then the guest is gone,
but the model still works on the answer.
"""

import asyncio
import time
from collections import Counter

from google.genai import errors
from line import Line, LineFull
from small_model import SmallModel

PATIENCE = 12  # seconds


async def guest(model, line):
    start = time.perf_counter()
    try:
        async with line.place():
            async for _ in model.generate_content_async(None):
                pass
    except LineFull:
        return "a polite no", time.perf_counter() - start
    except errors.ClientError:
        return "error 429", time.perf_counter() - start
    waited = time.perf_counter() - start
    if waited > PATIENCE:
        return "too late", waited
    return "in time", waited


async def main():
    print("100 guests at once, stand-in model with 10 places")
    kinds = ("in time", "too late", "a polite no", "error 429")
    print(
        f"{'':<12}",
        *(f"{k:>12}" for k in kinds),
        "  calls  slowest",
    )
    for name, line in {
        "no line": Line(places=1000),
        "endless line": Line(places=10, chairs=1000),
        "20 chairs": Line(places=10, chairs=20),
    }.items():
        model = SmallModel(seconds=3.0)
        ends = await asyncio.gather(
            *(guest(model, line) for _ in range(100))
        )
        count = Counter(end for end, _ in ends)
        slowest = max(waited for _, waited in ends)
        print(
            f"{name:<12}",
            *(f"{count[k]:>12}" for k in kinds),
            f"{model.calls:>7}{slowest:>7.1f} s",
            flush=True,
        )


if __name__ == "__main__":
    asyncio.run(main())
