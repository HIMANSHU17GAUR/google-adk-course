"""Our first call. Room seven can't sleep."""

import asyncio

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


async def main():
    phone = Phone(root_agent)
    await phone.call(say("hello"), say("wake_up"), say("breakfast"), say("thanks"))
    phone.save("first_call")


if __name__ == "__main__":
    asyncio.run(main())
