"""The guest interrupts. First with a good speaker, and then with a bad one."""

import asyncio

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, interrupt, say


async def main():
    for name, stops in ("good", True), ("bad", False):
        print(f"--- The speaker stops: {stops}")
        phone = Phone(root_agent, stops=stops)
        await phone.call(say("tomorrow"), interrupt("stop", after=5))
        phone.save(f"interrupt_{name}")


if __name__ == "__main__":
    asyncio.run(main())
