"""Failure 2: two guests ask for the last room at the same moment.

    python last_room.py          one try, with the replies
    python last_room.py 10       ten tries, counting double bookings
"""
import asyncio
import sys

from common import ask
from staydesk.hotel import BOOKINGS, ROOMS

GUESTS = ["Arjun", "Meera"]


async def one_try(k):
    ROOMS["Seaview"] = 1                    # one room left
    BOOKINGS.clear()
    replies = await asyncio.gather(*(
        ask(f"{g}{k}", f"Book Seaview tonight. My name is {g}.") for g in GUESTS))
    return replies, [guest for hotel, guest in BOOKINGS if hotel == "Seaview"]


async def main():
    tries = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    double = 0
    for k in range(tries):
        replies, sold = await one_try(k)
        double += len(sold) > 1
        if tries == 1:
            for guest, (answer, _, _) in zip(GUESTS, replies):
                print(f"{guest}: {answer}\n")
        print(f"try {k + 1}: 1 room available, {len(sold)} sold ({', '.join(sold)})")
    if tries > 1:
        print(f"\nDouble bookings: {double} of {tries} tries")

asyncio.run(main())
