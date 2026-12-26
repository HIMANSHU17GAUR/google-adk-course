"""Tools for the order assistant."""

from common import replies

# Sample data. In a real company this comes from the order system.
ORDERS = {
    'A-1001': {'state': 'packed', 'items': 3},
    'A-1002': {'state': 'sent', 'items': 1},
}


def get_order(order_id: str) -> dict:
    """Returns the state of one order.

    Args:
        order_id: The number of the order, for example 'A-1001'.
    """
    key = order_id.strip().upper()

    if key not in ORDERS:
        return replies.error(f'There is no order {key}.')

    return replies.success(order_id=key, **ORDERS[key])
