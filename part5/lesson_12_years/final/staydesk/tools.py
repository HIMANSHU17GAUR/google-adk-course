"""StayDesk's booking tools. The model asks; this code decides."""
import hashlib
import os
from datetime import date

from google.adk.tools import ToolContext
from .hotel_db import connect, nights

MAX_NIGHTS = 14


def problem_with(arrive, leave):
    """Why these dates cannot be used, or None."""
    try:
        first = date.fromisoformat(arrive)
        stay = (date.fromisoformat(leave) - first).days
    except ValueError:
        return "Dates must look like 2027-01-08."
    if stay < 1:
        return "The guest must leave after arriving."
    if stay > MAX_NIGHTS:
        return (f"More than {MAX_NIGHTS} nights: "
                "ask the front desk.")
    return None


def check_rooms(room_type: str, arrive: str, leave: str) -> dict:
    """Free rooms and the price for a stay.

    room_type: seaview-double, seaview-family or garden-double
    arrive, leave: dates such as 2027-01-08
    """
    if problem := problem_with(arrive, leave):
        return {"error": problem}
    db = connect(os.environ["STAYDESK_DB"])
    row = db.execute(
        "SELECT MIN(s.free) AS free, SUM(r.price) AS total,"
        " COUNT(*) AS found FROM stock s"
        " JOIN room_types r ON r.id = s.room_type"
        " WHERE r.id = ? AND s.night >= ? AND s.night < ?",
        (room_type, arrive, leave)).fetchone()
    db.close()
    if row["found"] < len(list(nights(arrive, leave))):
        return {"error": "Unknown room type, or not on sale yet."}
    return {"free": row["free"], "total_rs": row["total"] // 100}


def request_key(session, email, *stay):
    """The same wish gives the same key, each time it comes."""
    text = "|".join([session, email.strip().lower(), *stay])
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def book_room(room_type: str, arrive: str, leave: str, name: str,
              email: str, tool_context: ToolContext) -> dict:
    """Book one room, after the guest has agreed to the price."""
    if problem := problem_with(arrive, leave):
        return {"booked": False, "reason": problem}
    key = request_key(tool_context.session.id, email,
                      room_type, arrive, leave)
    db = connect(os.environ["STAYDESK_DB"])
    try:
        db.execute("BEGIN IMMEDIATE")    # one writer at a time
        answer = write_booking(db, key, room_type, arrive, leave,
                               name, email.strip().lower())
        db.execute("COMMIT" if answer["booked"] else "ROLLBACK")
        return answer
    except Exception:
        if db.in_transaction:
            db.execute("ROLLBACK")       # all of it, or nothing
        raise
    finally:
        db.close()


def write_booking(db, key, room_type, arrive, leave, name, email):
    old = db.execute("SELECT id, total FROM bookings"
                     " WHERE request = ?", (key,)).fetchone()
    if old:
        return {"booked": True, "id": old["id"],
                "total_rs": old["total"] // 100, "again": True}
    wanted = list(nights(arrive, leave))
    taken = db.execute(
        "UPDATE stock SET free = free - 1 WHERE room_type = ?"
        " AND night >= ? AND night < ? AND free > 0",
        (room_type, arrive, leave)).rowcount
    if taken < len(wanted):              # one night was full
        return {"booked": False, "reason": "No room every night"}
    return save(db, key, room_type, arrive, leave, name, email)


def save(db, key, room_type, arrive, leave, name, email):
    db.execute("INSERT INTO guests (name, email) VALUES (?,?)"
               " ON CONFLICT (email) DO NOTHING", (name, email))
    guest, price, count = db.execute(
        "SELECT (SELECT id FROM guests WHERE email = ?),"
        " (SELECT price FROM room_types WHERE id = ?),"
        " (SELECT COUNT(*) FROM bookings)",
        (email, room_type)).fetchone()
    total = price * len(list(nights(arrive, leave)))
    booking = f"SD-{1001 + count}"
    db.execute(
        "INSERT INTO bookings VALUES (?,?,?,?,?,?,?,'booked')",
        (booking, key, guest, room_type, arrive, leave, total))
    return {"booked": True, "id": booking,
            "total_rs": total // 100}
