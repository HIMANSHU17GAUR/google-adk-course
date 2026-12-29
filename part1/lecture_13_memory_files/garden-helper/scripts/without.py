"""March and May. The same customer, two conversations, and no memory."""

import asyncio

from agents.garden_helper.agent import root_agent
from scripts.helper import Shop


async def main():
    shop = Shop(root_agent)
    for talk, sentence in [("march", "I am Nora. We have a dog, Balu. He is one year old, and he eats every plant he finds!"),
                           ("march", "What can I plant next to the terrace? There is a lot of sun."),
                           ("may", "Hello, it's Nora. What can I plant under the big tree? It is quite dark there.")]:
        print(f"{talk:<6} Nora:  {sentence}\n       agent: {(await shop.say('nora', talk, sentence)).text}")


if __name__ == "__main__":
    asyncio.run(main())
