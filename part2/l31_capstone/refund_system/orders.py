"""A pretend order service: slow, and it fails sometimes."""
import asyncio

ORDERS = {
    "A-1001": {"owner": "asha", "item": "kettle",
               "price": 1500},
    "A-2002": {"owner": "asha", "item": "TV", "price": 42000},
    "B-3003": {"owner": "ravi", "item": "headphones",
               "price": 850},
}
_seen = set()


class OrderServiceDown(Exception):
    """The order service did not answer."""


async def fetch_order(order_id: str) -> dict | None:
    await asyncio.sleep(0.3)           # a network call
    if order_id not in _seen:          # first call fails
        _seen.add(order_id)
        raise OrderServiceDown(f"no answer for {order_id}")
    return ORDERS.get(order_id)
