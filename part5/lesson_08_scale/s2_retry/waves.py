"""When do the calls arrive? Without jitter they come in waves."""

import asyncio
import time

from retry import GUESTS, PLANS, guest
from small_model import SmallModel

SLOT = 0.4  # seconds
SHOWN = {
    "without jitter": "wait 1, 2, 4, 8",
    "with a lot of jitter": "  + a lot of jitter",
}


class Clock(SmallModel):
    """Writes down the moment of every call."""

    start: float = 0
    moments: list = []

    async def generate_content_async(self, request, stream=False):
        self.moments.append(time.perf_counter() - self.start)
        async for r in super().generate_content_async(request):
            yield r


async def calls_in_slots(plan):
    model = Clock(start=time.perf_counter(), moments=[])
    await asyncio.gather(
        *(guest(model, plan) for _ in range(GUESTS))
    )
    slots = [0] * 11
    for moment in model.moments:
        slots[min(int(moment / SLOT), 10)] += 1
    return slots


async def main():
    print("Calls to the stand-in model, one # for 5 calls")
    names = " ".join(f"{name:<44}" for name in SHOWN)
    print(f"time     {names}".rstrip())
    left, right = [
        await calls_in_slots(PLANS[p]) for p in SHOWN.values()
    ]
    for n in range(11):
        both = (left[n], right[n])
        bars = (f"{'#' * round(c / 5)} {c}".strip() for c in both)
        line = " ".join(f"{bar:<44}" for bar in bars)
        when = "later" if n == 10 else f"{n * SLOT:.1f} s"
        print(f"{when:<9}{line}".rstrip())


if __name__ == "__main__":
    asyncio.run(main())
