"""The YAML agent can use normal Python functions."""


def get_order(order_id: str) -> dict:
    """Returns the state of one order, for example "A-1001"."""
    orders = {"A-1001": "sent, arrives on Friday", "A-1002": "waiting for payment"}
    if order_id not in orders:
        return {"status": "error", "message": f"There is no order {order_id}."}
    return {"status": "success", "order_id": order_id, "state": orders[order_id]}
