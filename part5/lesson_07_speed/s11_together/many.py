"""30 guests ask at the same moment."""

import asyncio

from desks import ask
from hotel import hotel, index

GUESTS = 30


async def evening(version):
    """Seconds until the slowest guest has the full answer."""
    clocks = await asyncio.gather(
        *(ask(version) for _ in range(GUESTS))
    )
    return max(clock.total for clock in clocks)


async def main():
    async with hotel():
        await ask("+ no second agent")  # warm up, fill the cache
        print("stand-in model, seconds until the full answer")
        print("version                   1 guest   slowest of 30")
        for version in (
            "before",
            "+ better database code",
            "+ no second agent",
        ):
            index(wanted=version != "before")
            alone = (await ask(version)).total
            slowest = await evening(version)
            print(f"{version:<26}{alone:>7.1f}{slowest:>16.1f}")


asyncio.run(main())
