"""One guest, one question. What does each repair bring?"""

import asyncio

from desks import VERSIONS, ask
from hotel import hotel, index


async def main():
    async with hotel():
        await ask("+ no second agent")  # warm up, not counted
        print("stand-in model, seconds")
        print("version".ljust(26) + "first word   end   saved")
        last = None
        for version in VERSIONS:
            index(wanted=version != "before")
            clock = await ask(version)
            word, end = clock.first_word, round(clock.total, 2)
            saved = f"{last - end:8.2f}" if last else ""
            row = f"{word:>10.2f}{end:>6.2f}{saved}"
            print(f"{version:<26}{row}")
            last = end


asyncio.run(main())
