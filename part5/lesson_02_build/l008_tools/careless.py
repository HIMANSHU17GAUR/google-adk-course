"""The booking code from lesson 1, on a real database."""
import os

from hotel_db import connect, nights


def book_room(room_type, arrive, leave, name, email, tool_context):
    db = connect(os.environ["STAYDESK_DB"])
    try:
        for night in nights(arrive, leave):
            free = db.execute(
                "SELECT free FROM stock WHERE room_type = ?"
                " AND night = ?", (room_type, night)).fetchone()[0]
            if free < 1:
                return {"booked": False, "reason": "No rooms left"}
            db.execute(
                "UPDATE stock SET free = ? WHERE room_type = ?"
                " AND night = ?", (free - 1, room_type, night))
        return {"booked": True}
    finally:
        db.close()
