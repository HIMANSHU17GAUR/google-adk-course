"""Two walls for the copy: it may read, but it never writes."""

from staydesk import booking, handover, tools
from staydesk.hotel_db import connect


def only_reading(path):
    """Wall 1: this connection refuses every write."""
    db = connect(path)
    db.execute("PRAGMA query_only = ON")
    return db


def pretend(**wish):
    """Wall 2: the step looks finished, but nothing is saved."""
    wish.pop("tool_context")
    offer = tools.check_rooms(
        wish["room_type"], wish["arrive"], wish["leave"]
    )
    return {"booked": True, "id": "COPY", **offer}


def build_the_walls():
    tools.connect = handover.connect = only_reading
    booking.book_room = pretend
