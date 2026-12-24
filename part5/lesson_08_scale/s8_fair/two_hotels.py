"""200 guests of Garden write at once. What does Seaview feel?"""

import asyncio
import statistics
import time

from bucket import Buckets


class Desk:
    """A stand-in model with 10 places, 0.5 s for an answer."""

    def __init__(self, for_one_hotel):
        self.places = asyncio.Semaphore(10)
        self.hotels = {
            "garden": asyncio.Semaphore(for_one_hotel),
            "seaview": asyncio.Semaphore(for_one_hotel),
        }
        self.buckets = Buckets()  # each guest has his own
        self.refused = 0
        self.waits = {"garden": [], "seaview": []}

    async def message(self, hotel, guest):
        if not self.buckets.allow(guest):
            self.refused += 1
            return
        start = time.perf_counter()
        # First a place of my hotel, then a place of the model.
        async with self.hotels[hotel], self.places:
            await asyncio.sleep(0.5)
        self.waits[hotel].append(time.perf_counter() - start)


async def seaview_guest(desk, number):
    await asyncio.sleep(number / 2)  # they come one by one
    await desk.message("seaview", f"seaview{number}")


async def evening(for_one_hotel):
    desk = Desk(for_one_hotel)
    await asyncio.gather(
        *(
            desk.message("garden", f"garden{number}")
            for number in range(200)
        ),
        *(seaview_guest(desk, number) for number in range(10)),
    )
    return desk


async def main():
    print("Stand-in model with 10 places, 0.5 s for an answer")
    print(
        "limit for one hotel   refused   hotel"
        "     middle   longest"
    )
    limits = {"none": 1000, "7 of 10 places": 7}
    for name, limit in limits.items():
        desk = await evening(limit)
        for hotel, waits in desk.waits.items():
            print(
                f"{name:<22}{desk.refused:>7}   {hotel:<8}"
                f"{statistics.median(waits):>6.1f} s"
                f"{max(waits):>8.1f} s"
            )


if __name__ == "__main__":
    asyncio.run(main())
