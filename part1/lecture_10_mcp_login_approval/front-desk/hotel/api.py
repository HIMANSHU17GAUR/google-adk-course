"""The booking system of the hotel. It is an old program with a web address, and it knows nothing about agents."""

import os

import uvicorn
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

ROOMS = {3: ("single", 80, 5000), 5: ("double", 110, 5000), 7: ("double", 110, 7500), 12: ("family", 160, 9900)}
START = [
    {"id": "B-101", "guest": "Ines Costa", "room": 12, "first_night": "2027-04-02", "nights": 3, "status": "booked"},
    {"id": "B-102", "guest": "Omar Haddad", "room": 5, "first_night": "2026-12-18", "nights": 2, "status": "left"},
    {"id": "B-103", "guest": "Yuki Mori", "room": 7, "first_night": "2027-01-08", "nights": 4, "status": "booked"},
]
bookings = [dict(b) for b in START]
key_header = APIKeyHeader(name="X-Api-Key")


def check(key: str = Depends(key_header)):
    if key != os.environ.get("BOOKING_KEY", "hotel-key-55"):
        raise HTTPException(401, "wrong key")


class NewBooking(BaseModel):
    guest: str
    room: int
    first_night: str
    nights: int


app = FastAPI(title="Bookings of Hotel Blue Door", version="3.2", dependencies=[Depends(check)],
              servers=[{"url": "http://127.0.0.1:8902"}])


@app.get("/rooms", operation_id="listRooms",
         summary="Shows all rooms, with the price of one night in euros, and the deposit in cents.")
def list_rooms():
    return [{"room": n, "kind": kind, "price": price, "deposit": cents} for n, (kind, price, cents) in ROOMS.items()]


@app.get("/bookings", operation_id="findBookings", summary="Finds the bookings of a guest.")
def find_bookings(guest: str):
    return [b for b in bookings if guest.lower() in b["guest"].lower()]


@app.post("/bookings", operation_id="createBooking", summary="Books a room for a guest.")
def create_booking(new: NewBooking):
    if new.room not in ROOMS:
        raise HTTPException(404, f"There is no room {new.room}.")
    bookings.append({"id": f"B-{101 + len(bookings)}", **new.model_dump(), "status": "booked"})
    return bookings[-1]


@app.delete("/bookings/{booking_id}", operation_id="cancelBooking", summary="Cancels one booking.")
def cancel_booking(booking_id: str):
    for booking in bookings:
        if booking["id"] == booking_id:
            booking["status"] = "cancelled"
            return booking
    raise HTTPException(404, f"There is no booking {booking_id}.")


@app.delete("/bookings", operation_id="deleteAllBookings", summary="Deletes everything. Only for the end of the year.")
def delete_all():
    bookings.clear()
    return {"left": 0}


if __name__ == "__main__":
    uvicorn.run(app, port=8902, log_level="warning")
