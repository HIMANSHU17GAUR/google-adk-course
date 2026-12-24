"""One noisy guest sends 200 messages. Ten others send one."""

import asyncio
import statistics
import time

from bucket import Buckets


class Desk:
    """A stand-in model with 10 places, 0.5 s for an answer."""

    def __init__(self, buckets):
        self.places = asyncio.Semaphore(10)  # a fair line
        self.buckets = buckets
        self.answered = {"noisy": [], "normal": []}  # seconds
        self.refused = {"noisy": 0, "normal": 0}

    async def message(self, guest, kind):
        if self.buckets and not self.buckets.allow(guest):
            self.refused[kind] += 1  # "one moment, please"
            return
        start = time.perf_counter()
        async with self.places:
            await asyncio.sleep(0.5)
        self.answered[kind].append(time.perf_counter() - start)


async def normal_guest(desk, number):
    await asyncio.sleep(number / 2)  # they come one by one
    await desk.message(f"guest{number}", "normal")


async def evening(buckets):
    desk = Desk(buckets)
    await asyncio.gather(
        *(desk.message("robot", "noisy") for _ in range(200)),
        *(normal_guest(desk, number) for number in range(10)),
    )
    return desk


async def main():
    print("Stand-in model with 10 places, 0.5 s for an answer")
    print(
        "limit    guest    answers  refused  middle wait  longest"
    )
    for limit, buckets in (("none", None), ("bucket", Buckets())):
        desk = await evening(buckets)
        for kind, waits in desk.answered.items():
            print(
                f"{limit:<9}{kind:<9}{len(waits):>7}"
                f"{desk.refused[kind]:>9}"
                f"{statistics.median(waits):>11.1f} s"
                f"{max(waits):>7.1f} s"
            )


if __name__ == "__main__":
    asyncio.run(main())
