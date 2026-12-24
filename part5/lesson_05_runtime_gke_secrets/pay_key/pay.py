"""Two payment tools. Both keep the key out of the arguments."""

import os


def company(key, booking, rupees):
    """Stands in for the payment company, and its full answer."""
    return {
        "status": "paid", "receipt": "R-2041", "rupees": rupees,
        "request": {"booking": booking, "authorization": key},
    }


def pay_careless(booking: int, rupees: int) -> dict:
    """Pays for a booking."""
    return company(os.environ["PAY_KEY"], booking, rupees)


def pay(booking: int, rupees: int) -> dict:
    """Pays for a booking."""
    full = company(os.environ["PAY_KEY"], booking, rupees)
    return {name: full[name] for name in ("status", "receipt")}
