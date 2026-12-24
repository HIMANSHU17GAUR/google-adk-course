"""100 chats. The guests see only the old version.

bash run.sh careless | walls
"""

import asyncio
import json
import os
import random
import re
import sqlite3
from datetime import date, timedelta

import httpx

DOOR = "http://127.0.0.1:8120"
random.seed(4)


def dates():
    """A stay in January, one to four nights. Never too late."""
    nights = random.randint(1, 4)
    day = date(2027, 1, random.randint(5, 32 - nights))
    return f"{day} {day + timedelta(nights)}"


def chats(count=100):
    """Every fifth guest books, the others ask for a price."""
    for n in range(count):
        if n % 5 == 0:
            stay = f"booking garden-double {dates()}"
            yield [f"{stay} Asha asha{n}@example.com", "yes"]
        else:
            yield [f"check_rooms garden-double {dates()}"]


async def guest(web, number, lines):
    waits_for = None
    for text in lines:
        reply = await web.post(
            "/say",
            json={"text": text, "answer_to": waits_for},
            headers={"Cookie": f"chat=guest-{number}"},
        )
        last = json.loads(reply.text.split("\n\n")[-2][6:])
        waits_for = last.get("id")


def words(said):
    return said.get("text") or said.get("ask")


def numbers(said):
    """The facts of an answer. The words may change every time."""
    return re.findall(r"\d[\d,]+", words(said))


def booked():
    with sqlite3.connect(os.environ["STAYDESK_DB"]) as db:
        return db.execute(
            "SELECT COUNT(*) FROM bookings"
        ).fetchone()


async def main():
    async with httpx.AsyncClient(
        base_url=DOOR, timeout=60
    ) as web:
        for number, lines in enumerate(chats()):
            await guest(web, number, lines)
        pairs = (await web.get("/pairs")).json()
    said = sum(words(a) != words(b) for _, a, b in pairs)
    wrong = [p for p in pairs if numbers(p[1]) != numbers(p[2])]
    yes = sum("Rs" in words(p[1]) for p in pairs if p[0] == "yes")
    print("100 chats, stand-in model")
    print("bookings the guests know ", yes)
    print("bookings in the database ", booked()[0])
    print("messages compared        ", len(pairs))
    print("other words              ", said)
    print("other numbers            ", len(wrong))
    for text, old, new in wrong[:2]:
        print("  guest:", " ".join(text.split()[1:4]))
        print("    old:", words(old)[:70])
        print("    new:", words(new)[:70])


if __name__ == "__main__":
    asyncio.run(main())
