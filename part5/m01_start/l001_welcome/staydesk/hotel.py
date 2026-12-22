"""A tiny hotel system. Version 0: it works on a laptop, for one guest."""
import asyncio

ROOMS = {"Seaview": 1, "Garden": 4}   # rooms left tonight
BOOKINGS = []


async def database_trip():
    """Stands in for the time a real database takes."""
    await asyncio.sleep(0.3)


async def check_rooms(hotel: str) -> dict:
    """How many rooms are free tonight. hotel: Seaview or Garden."""
    await database_trip()
    if hotel not in ROOMS:
        return {"error": "Unknown hotel. Use Seaview or Garden."}
    return {"hotel": hotel, "free": ROOMS[hotel]}


async def book_room(hotel: str, guest: str) -> dict:
    """Book one room tonight for a guest."""
    free = ROOMS.get(hotel, 0)     # 1. read how many are left
    if free < 1:
        return {"booked": False, "reason": "No rooms left"}
    await database_trip()          # 2. time passes
    ROOMS[hotel] = free - 1        # 3. write the new number
    BOOKINGS.append((hotel, guest))
    return {"booked": True, "hotel": hotel, "guest": guest}
