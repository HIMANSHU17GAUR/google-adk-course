"""The tools of Red Tulip, an invented flower shop. Two of them have a problem, on purpose."""

import asyncio
import os
import random
import time

ORDERS = {
    "T-501": {"flowers": "10 red tulips", "day": "Friday", "status": "is being packed"},
    "T-502": {"flowers": "sunflowers", "day": "Thursday", "status": "is on its way"},
    "T-503": {"flowers": "white roses", "day": "Saturday", "status": "is paid"},
}
KINDS = ["tulips", "roses", "sunflowers", "lilies", "daisies", "orchids"]
COLOURS = ["red", "white", "yellow", "pink", "orange", "purple", "blue", "mixed", "cream", "green"]
CARE = (
    "Cut the stems a little, at an angle, and give the flowers fresh water every second day. "
    "Keep them away from the sun and from fruit. Take out old leaves, because they make the water bad. "
    "Clean the vase with hot water before you use it, and don't fill it to the top. "
    "In a cool room, the flowers live two or three days longer. Lilies are dangerous for cats."
)


def find_order(number: str) -> dict:
    """Finds an order. The number looks like T-501."""
    order = ORDERS.get(number.strip().upper())
    return order or {"error": f"There is no order with the number {number}."}


def free_times(day: str) -> dict:
    """Asks the delivery partner which times are still free on this day."""
    if os.getenv("PARTNER") == "down":
        raise ConnectionError("The delivery partner doesn't answer.")
    slow = random.random() < float(os.getenv("SLOW", "0.3"))  # three of ten calls have to wait
    time.sleep(6 if slow else 0.3)
    return {"day": day, "free": ["9 to 11", "14 to 16", "18 to 20"]}


async def free_times_better(day: str) -> dict:
    """Asks the delivery partner which times are still free on this day."""
    if os.getenv("PARTNER") == "down":
        raise ConnectionError("The delivery partner doesn't answer.")
    slow = random.random() < float(os.getenv("SLOW", "0.3"))
    try:
        async with asyncio.timeout(2):  # we don't wait longer than two seconds
            await asyncio.sleep(6 if slow else 0.3)  # and nobody else has to wait for us
    except TimeoutError:
        return {"error": "The delivery partner is too slow at the moment."}
    return {"day": day, "free": ["9 to 11", "14 to 16", "18 to 20"]}


def show_flowers(kind: str) -> dict:
    """Shows which flowers of this kind we have, with the price. For example: roses."""
    if os.getenv("RELEASE", "1") == "2":  # the new release: "simply give the model everything"
        return {
            "flowers": [
                {"name": f"{c} {k}", "price": 19 + 2 * i, "currency": "euros", "care": CARE}
                for k in KINDS
                for i, c in enumerate(COLOURS)
            ]
        }
    kind = kind.strip().lower()
    if os.getenv("RELEASE") == "3":  # "white roses" -> "roses"
        kind = next((k for k in KINDS if k in kind), kind)
    found = [{"name": f"{c} {kind}", "price": 19 + 2 * i} for i, c in enumerate(COLOURS[:4])]
    return {"flowers": found} if kind in KINDS else {"error": f"We don't have {kind}. We have {KINDS}."}
