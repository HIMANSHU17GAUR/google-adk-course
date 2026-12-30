"""A normal day in the shop: python -m scripts.day 60   (60 questions from 8 customers)"""

import asyncio
import random
import sys
from pathlib import Path

from scripts.ask import ask, runner
from watch.meter import Meter

QUESTIONS = [line.split(" | ") for line in Path("questions/day.txt").read_text().splitlines()]
CUSTOMERS = ["Aylin", "Bo", "Carla", "Dev", "Emma", "Finn", "Gita", "Hugo"]


async def main(count: int):
    random.seed(7)  # the same customers and the same questions each time
    plan = [
        (random.choice(QUESTIONS), "Hugo" if i % 3 == 0 else random.choice(CUSTOMERS))
        for i in range(count)
    ]
    random.seed()
    run, door = runner(Meter()), asyncio.Semaphore(6)  # never more than six at once

    async def one(question, user):
        async with door:
            await ask(question[1], user, question[0], run)

    await asyncio.gather(*(one(*p) for p in plan))
    print(count, "questions answered")


asyncio.run(main(int(sys.argv[1])))
