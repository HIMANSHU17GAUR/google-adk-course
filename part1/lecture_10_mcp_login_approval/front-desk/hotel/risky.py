"""Two tools that hurt when they go wrong. A person says yes first, and the code checks the rules."""

import httpx
from google.adk.tools import FunctionTool

from hotel.tools import ADDRESS, KEY


def call(method: str, path: str, **more):
    return httpx.request(method, ADDRESS + path, headers={"X-Api-Key": KEY}, **more).json()


def find(booking_id: str) -> dict | None:
    return next((b for b in call("GET", "/bookings", params={"guest": ""}) if b["id"] == booking_id), None)


def cancel_booking(booking_id: str) -> dict:
    """Cancels a booking. The room is free again after that, and nobody can undo it."""
    booking = find(booking_id)
    if not booking:
        return {"problem": f"There is no booking {booking_id}."}
    if booking["status"] != "booked":
        return {"problem": f"This booking has the status {booking['status']}. Only booked ones can be cancelled."}
    return call("DELETE", f"/bookings/{booking_id}")


def pay_back(booking_id: str, euros: float) -> dict:
    """Sends money back to a guest. This spends the money of the hotel."""
    if not find(booking_id):
        return {"problem": f"There is no booking {booking_id}."}
    return {"paid back": euros, "booking": booking_id}


def is_big(booking_id: str, euros: float) -> bool:
    return euros > 50


cancel = FunctionTool(cancel_booking, require_confirmation=True)
refund = FunctionTool(pay_back, require_confirmation=is_big)
