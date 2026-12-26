"""The tools of the parcel agent. All data is invented."""

PARCELS = {
    "A100": {"status": "on the way", "city": "Berlin", "day": "Tuesday"},
    "A101": {"status": "delivered", "city": "Munich", "day": "Monday"},
    "A102": {"status": "lost", "city": "Hamburg", "day": "unknown"},
    "A103": {"status": "waiting in the shop", "city": "Cologne", "day": "today"},
}


def get_parcel(number: str) -> dict:
    """Finds one parcel. Use it for each question about a parcel.

    Args:
        number: The number of the parcel, for example A100.
    """
    parcel = PARCELS.get(number.upper())
    if parcel is None:
        return {"error": f"There is no parcel {number}."}
    return {"number": number.upper(), **parcel}


def open_ticket(number: str, reason: str) -> dict:
    """Opens a ticket for a person in the service team.

    Use it only when a parcel is lost or damaged.
    """
    return {"ticket": f"T-{number.upper()}", "reason": reason, "answer_in": "24 hours"}
