"""Guests who book. 8 of 100 have a letter like é or ü."""

import asyncio
import json
import random

DOOR = "http://127.0.0.1:8110"
PLAIN = "Asha Rao, Ravi Kumar, Meera, John Smith, Li Wei".split(
    ", "
)
OTHER = "Zoë Müller, José García, आशा राव".split(", ")


def names(count, seed=1):
    """The same guests in every test, in a mixed order."""
    dice = random.Random(seed)
    few = count * 8 // 100
    mixed = [dice.choice(OTHER) for _ in range(few)]
    mixed += [dice.choice(PLAIN) for _ in range(count - few)]
    dice.shuffle(mixed)
    return mixed


async def say(web, chat, text, answer_to=None):
    reply = await web.post(
        "/say",
        json={"text": text, "answer_to": answer_to},
        headers={"Cookie": f"chat={chat}"},
    )
    lines = reply.text.split("\n\n")
    return [json.loads(line[6:]) for line in lines if line]


async def book(web, number, name):
    """One guest, two messages. True: the room is booked."""
    chat = f"guest-{number}"
    wish = f"Book for {name}, guest{number}@example.com"
    question = (await say(web, chat, wish))[-1]
    last = (await say(web, chat, "yes", question["id"]))[-1]
    return "final" in last["text"]


async def crowd(web, people, at_once=20):
    """Guests come one after the other, 20 are in the hotel."""
    places = asyncio.Semaphore(at_once)

    async def one(number, name):
        async with places:
            return await book(web, number, name)

    jobs = [one(n, name) for n, name in enumerate(people)]
    return await asyncio.gather(*jobs)
