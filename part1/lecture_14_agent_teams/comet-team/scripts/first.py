"""Lena has two questions. Who answers?"""

import asyncio

from agents.comet.team import front_desk
from scripts.helper import Talk, nice


async def main():
    talk = Talk(front_desk)
    for question in ("Hello!", "My bill is wrong. I think I paid twice in December.", "And which month was that again?",
                     "By the way, my wifi is so slow in the evening."):
        result = await talk.say(question)
        print(f"\nLena: {question}")
        for step in result.path:
            print(f"      {step}")
        print(nice(f"{result.who}: {result.text}"))
        print(f"      {sum(result.tokens):,} tokens")


if __name__ == "__main__":
    asyncio.run(main())
