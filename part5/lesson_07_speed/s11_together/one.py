"""Where do the seconds go? python one.py before | after"""

import asyncio
import sys

from desks import ASKED, ask
from hotel import hotel, index

NAMES = {"before": "before", "after": "+ no second agent"}


async def main(version):
    async with hotel():
        index(wanted=version == "after")
        await ask(NAMES["after"])  # warm up, fills the cache
        clock = await ask(NAMES[version])
    print(f"{version}, with the stand-in model")
    print("guest:", ASKED)
    clock.show()


asyncio.run(main(sys.argv[1]))
