"""We change the key while three web pages ask all the time.

python rotate.py      no model
"""

import asyncio
import secrets
import time

import door
import httpx

OLD, NEW = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
# In which second does each page get the new key?
PAGES = {"seaview": 3, "garden": 4, "partner": 7}
STORIES = {  # second: the keys that open the door from now on
    "one key, changed at once": {
        2: {"new": NEW},
    },
    "two keys, old one out too early": {
        2: {"old": OLD, "new": NEW},
        5: {"new": NEW},
    },
    "two keys, old one out when unused": {
        2: {"old": OLD, "new": NEW},
        8: {"new": NEW},
    },
}


async def page(name, change, start):
    """Asks 20 times a second. How often is it refused?"""
    refused = 0
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=door.app),
        base_url="http://desk",
    ) as web:
        while (now := time.perf_counter() - start) < 9:
            key = NEW if now >= change else OLD
            names = {"X-Key": key, "X-Page": name}
            got = await web.get("/rooms", headers=names)
            refused += got.status_code == 401
            await asyncio.sleep(0.05)
    return refused


async def owner(steps):
    """Changes the list of valid keys, step by step."""
    before = 0
    for second, keys in steps.items():
        await asyncio.sleep(second - before)
        door.save_keys(**keys)
        before = second


async def main():
    title = "requests refused, for each web page"
    print(f"{title:<36}", *(f"{p:>8}" for p in PAGES))
    for story, steps in STORIES.items():
        door.save_keys(old=OLD)
        start = time.perf_counter()
        *refused, _ = await asyncio.gather(
            *(page(p, s, start) for p, s in PAGES.items()),
            owner(steps),
        )
        print(f"{story:<36}", *(f"{n:>8}" for n in refused))


if __name__ == "__main__":
    asyncio.run(main())
    door.FILE.unlink()
