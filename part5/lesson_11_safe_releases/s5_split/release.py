"""A new version for 1,000 guests: all at once, or as a canary.

python release.py all          (first: source start.sh 2)
python release.py canary
"""

import asyncio
import sys

import httpx
from guests import DOOR, crowd, names

GUESTS = 1000
STEPS = {5: 30, 50: 60}  # share: good bookings before we go up


def what_now(share, good, bad):
    """The rule. It is written down before the release."""
    if bad >= 2:
        return 0  # back to the old version
    if share in STEPS and bad == 0 and good >= STEPS[share]:
        return 50 if share == 5 else 100
    return share


async def look(web):
    """What the door knows about the new version."""
    n = (await web.get("/numbers")).json()
    bad = n.get("new sorry", 0)
    # a booking is two messages: the wish, and the yes
    return n, n.get("new answers", 0) // 2 - bad, bad


async def watch(web, job):
    """Looks five times a second, and turns the wheel alone."""
    share, before = 5, 0
    await web.put("/share/5")
    print("stand-in model, canary with 5, 50 and 100 %")
    print("guests so far   new version gets   it booked   errors")
    while share and not job.done():
        await asyncio.sleep(0.2)
        n, good, bad = await look(web)
        after = what_now(share, good - before, bad)
        if after != share:
            guests = sum(n[k] for k in n if "answers" in k) // 2
            print(f"{guests:>13}{share:>17} %{good:>12}{bad:>9}")
            await web.put(f"/share/{after}")
            share, before = after, good
    print("at the end:  the new version gets", share, "%")


async def main(plan):
    async with httpx.AsyncClient(
        base_url=DOOR, timeout=60
    ) as web:
        await web.put(f"/share/{100 if plan == 'all' else 0}")
        job = asyncio.create_task(crowd(web, names(GUESTS)))
        if plan == "canary":
            await watch(web, job)
        else:
            print("stand-in model, the new version gets 100 %")
        booked = await job
        n, *_ = await look(web)
    hit = booked.count(False)
    not_ok = n.get("old not 200", 0) + n.get("new not 200", 0)
    print(f"{GUESTS} guests, and {hit} of them got an error")
    print(f"{not_ok} answers had another code than 200 OK")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
