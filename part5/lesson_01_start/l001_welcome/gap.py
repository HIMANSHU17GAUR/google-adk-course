"""How close must two bookings be to sell one room twice?"""
import asyncio
from staydesk.hotel import BOOKINGS, ROOMS, book_room


async def two_guests(gap):
    ROOMS["Seaview"] = 1               # one room left
    BOOKINGS.clear()
    first = asyncio.create_task(book_room("Seaview", "Arjun"))
    await asyncio.sleep(gap)           # the second guest is later
    await book_room("Seaview", "Meera")
    await first
    return len(BOOKINGS)


async def main():
    for gap in [0, 0.1, 0.2, 0.4, 0.8]:
        sold = [await two_guests(gap) for _ in range(10)]
        print(f"{gap} s apart: sold twice in "
              f"{sold.count(2)} of 10 tries")

asyncio.run(main())
