"""What the bike desk can do."""

from datetime import date

from google.adk.tools import ToolContext

from shop.bikes import BOOKINGS, FULL, PRICES, TODAY


def price(bike: str, days: int) -> dict:
    """The price for one bike. From three days on, it's 10 percent less.

    Args:
        bike: city bike, mountain bike, kids bike or e-bike
        days: how many days
    """
    if bike not in PRICES:
        return {"error": f"We have: {', '.join(PRICES)}"}
    days = int(days)  # sometimes, the model sends "4" and not 4
    euros = PRICES[bike] * days
    return {"bike": bike, "days": days, "euros": round(euros * (0.9 if days > 2 else 1))}


def is_free(bike: str, day: str) -> dict:
    """Is there still a bike on this day?

    Args:
        bike: city bike, mountain bike, kids bike or e-bike
        day: like 2027-06-19
    """
    return {"bike": bike, "day": day, "free": (bike, day) not in FULL}


def find_booking(number: str, tool_context: ToolContext) -> dict:
    """Shows a booking.

    Args:
        number: like B-201
    """
    changed = tool_context.state.get(number)
    return changed or BOOKINGS.get(number) or {"error": "There is no booking with this number."}


def cancel_booking(number: str, tool_context: ToolContext) -> dict:
    """Cancels a booking. Until two days before: all the money back. Later: 50 percent.

    Args:
        number: like B-201
    """
    booking = find_booking(number, tool_context)
    if "error" in booking or booking.get("cancelled"):
        return booking
    left = (date.fromisoformat(booking["day"]) - date.fromisoformat(TODAY)).days
    back = booking["paid"] if left >= 2 else booking["paid"] / 2
    tool_context.state[number] = {**booking, "cancelled": True, "euros_back": back}
    return {"number": number, "cancelled": True, "euros_back": back}


def move_booking(number: str, new_day: str, tool_context: ToolContext) -> dict:
    """Moves a booking to another day. This costs nothing.

    Args:
        number: like B-201
        new_day: like 2027-06-20
    """
    booking = find_booking(number, tool_context)
    if "error" in booking or booking.get("cancelled"):
        return booking
    if not is_free(booking["bike"], new_day)["free"]:
        return {"error": f"There is no {booking['bike']} left on {new_day}."}
    tool_context.state[number] = {**booking, "day": new_day}
    return {"number": number, "new_day": new_day, "euros": 0}
