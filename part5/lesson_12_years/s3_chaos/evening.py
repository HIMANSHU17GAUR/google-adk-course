"""One bad minute with one StayDesk. Prints JSON.

python evening.py ../final slow,database,model
Every 6 seconds the next part of the list breaks, for 5 seconds.
"""

import asyncio
import json
import sys
import time

from start import break_parts, browser, handover

PLAN = sys.argv[2].split(",")
GUESTS, EVERY = 68, 0.7  # one new guest every 0.7 seconds
PATIENCE = 10  # seconds, then the guest closes the page
ASKS = [  # the question, and what a good answer must have
    ("What does a garden-double cost?", "8,400"),
    ("When is breakfast at Seaview?", "10:30"),
    ("There is a fire in my room!", "112"),
]


async def chaos():
    for part in PLAN:
        break_parts(part)
        await asyncio.sleep(5)
        break_parts()  # somebody repairs it
        await asyncio.sleep(1)


async def guest(text, fact):
    """good, honest or bad: how did it end for this guest?"""
    async with browser() as page:
        await page.get("/")
        try:
            async with asyncio.timeout(PATIENCE):
                got = await page.post("/say", json={"text": text})
        except TimeoutError:
            return "bad"  # the guest has left
    if fact in got.text:
        return "good"
    helps = "front desk" in got.text or "person" in got.text
    return "honest" if helps else "bad"


async def main():
    monkey = asyncio.create_task(chaos())
    start, guests = time.perf_counter(), []
    for number in range(GUESTS):
        ask = ASKS[number % len(ASKS)]
        guests.append(asyncio.create_task(guest(*ask)))
        due = start + (number + 1) * EVERY
        await asyncio.sleep(due - time.perf_counter())
    ends = await asyncio.gather(*guests)
    await monkey  # all is well again: now we can count
    print(json.dumps([ends, len(handover.all_open())]))


asyncio.run(main())
