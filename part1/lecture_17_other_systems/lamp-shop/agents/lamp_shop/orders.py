"""The orders of the lamp shop."""

ORDERS = {
    "1001": {"customer": "Ida Berg", "what": "a green desk lamp", "price": 48.00, "parcel": "RF-4471"},
    "1002": {"customer": "Tom Weber", "what": "a small lighthouse lamp", "price": 32.50, "parcel": "RF-4472"},
}


def find_order(order: str) -> dict:
    """Finds an order of the lamp shop. It also tells you the number of the parcel."""
    return ORDERS.get(order.strip(), {"error": f"There is no order {order}."})
