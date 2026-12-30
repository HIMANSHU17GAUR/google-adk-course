"""The guest shows a photo with the phone, and asks about it."""

import asyncio

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say, show


async def main():
    phone = Phone(root_agent)
    await phone.call(show("heating"), say("heating"))
    phone.save("photo")


if __name__ == "__main__":
    asyncio.run(main())
