"""Before we throw the old key away: who still uses it?

python who.py
"""

import asyncio
import time

import door
from rotate import NEW, OLD, PAGES, page


async def look():
    """Every second: which page came with the old key?"""
    print("second   still with the old key")
    for second in range(1, 9):
        door.used.clear()
        await asyncio.sleep(1)
        names = {who for key, who in door.used if key == "old"}
        still = ", ".join(p for p in PAGES if p in names)
        print(f"{second:>6}   {still or 'nobody: now it can go'}")


async def main():
    door.save_keys(old=OLD, new=NEW)
    start = time.perf_counter()
    pages = (page(p, s, start) for p, s in PAGES.items())
    await asyncio.gather(look(), *pages)


asyncio.run(main())
door.FILE.unlink()
