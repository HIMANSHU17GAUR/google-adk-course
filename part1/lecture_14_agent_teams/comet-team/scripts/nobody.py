"""Messages that belong to nobody. What does the team do with them?"""

import asyncio

from agents.comet.team import front_desk
from scripts.helper import Talk
from scripts.messages import NOBODY


async def main():
    for text in NOBODY:
        results = await asyncio.gather(*(Talk(front_desk).say(text) for _ in range(5)))
        desks = [result.who for result in results]
        print(f"\n{text}")
        for desk in dict.fromkeys(desks):
            print(f"   {desks.count(desk)} of 5  {desk}: {results[desks.index(desk)].text[:82]}")


if __name__ == "__main__":
    asyncio.run(main())
