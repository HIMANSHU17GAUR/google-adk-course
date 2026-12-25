"""Three guests on five days, in one StayDesk. Prints JSON.

python guests.py ../final
"""

import asyncio
import json
import time

from start import break_parts, browser

PATIENCE = 10  # seconds, then the guest closes the page
ASKS = {
    "price": "What does a garden-double cost?",
    "breakfast": "When is breakfast at Seaview?",
    "fire": "There is a fire in my room!",
}


async def guest(text):
    """The last text that this guest sees, and the seconds."""
    start, seen = time.perf_counter(), ""
    async with browser() as page:
        await page.get("/")
        try:
            async with asyncio.timeout(PATIENCE):
                got = await page.post("/say", json={"text": text})
            last = got.text.strip().split("\n\n")[-1]
            seen = json.loads(last[6:])["text"]
        except TimeoutError:
            pass
    return seen, round(time.perf_counter() - start, 1)


async def main():
    for part in "nothing model slow search database".split():
        break_parts(part)
        seen = await asyncio.gather(*map(guest, ASKS.values()))
        print(json.dumps([part, dict(zip(ASKS, seen))]))


if __name__ == "__main__":
    asyncio.run(main())
