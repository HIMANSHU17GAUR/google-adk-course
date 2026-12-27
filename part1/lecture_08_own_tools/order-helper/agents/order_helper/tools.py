"""The five tools of the order helper. The rules of the shop live here, and not in the prompt."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from google.adk.tools import ToolContext

from shop.database import connect

RETURN_DAYS = 30


def _today() -> date:
    return datetime.now(ZoneInfo("Europe/Lisbon")).date()


def _my_order(order_id: str, tool_context: ToolContext, db) -> dict | None:
    """Gives an order only to the customer who is logged in."""
    customer = tool_context.state["user:customer_id"]
    row = db.execute("SELECT * FROM orders WHERE id = ? AND customer = ?",
                     [order_id.strip().upper(), customer]).fetchone()
    return dict(row) if row else None


def _not_found(order_id: str) -> dict:
    return {"problem": f"There is no order {order_id} in this account.",
            "help": "Order numbers look like A-1042. If the customer forgot a part, try again. "
                    "If not, ask for the number."}


def get_today() -> dict:
    """Gives the date of today. Use it for every question with a date in it."""
    return {"today": _today().isoformat(), "weekday": _today().strftime("%A")}


def get_order(order_id: str, tool_context: ToolContext) -> dict:
    """Shows one order of this customer: item, price, status, and the last day for a return.

    Args:
        order_id: The number of the order, for example A-1042.
    """
    with connect(read_only=True) as db:
        order = _my_order(order_id, tool_context, db)
    if not order:
        return _not_found(order_id)
    result = {"order_id": order["id"], "item": order["item"], "size": order["size"],
              "price": f"{order['cents'] / 100:.2f} EUR", "status": order["status"]}
    if order["delivered"]:
        last = date.fromisoformat(order["delivered"]) + timedelta(days=RETURN_DAYS)
        result |= {"delivered": order["delivered"], "last_day_for_return": last.isoformat()}
    return result


def check_stock(item: str, size: str = "-") -> dict:
    """Shows how many pieces of an item are in the store room.

    Args:
        item: The name of the product, for example rain jacket.
        size: S, M, L or a shoe size. Leave it out if the item has no size.
    """
    with connect(read_only=True) as db:
        rows = db.execute("SELECT size, pieces FROM stock WHERE item = ?", [item.lower()]).fetchall()
    if not rows:
        return {"problem": f"We do not sell {item}.", "help": "Say it honestly. Do not invent items."}
    sizes = {row["size"]: row["pieces"] for row in rows}
    if size not in sizes:
        return {"problem": "The size is missing, or we do not have it.", "all_sizes": sizes}
    return {"item": item, "size": size, "pieces": sizes[size], "all_sizes": sizes}


def change_address(order_id: str, street: str, city: str, tool_context: ToolContext) -> dict:
    """Changes the delivery address of an order. Only call it when the customer gave street and city.

    Args:
        order_id: The number of the order, for example A-1044.
        street: Street and house number.
        city: The city.
    """
    with connect() as db:
        order = _my_order(order_id, tool_context, db)
        if not order:
            return _not_found(order_id)
        changed = db.execute("UPDATE orders SET address = ? WHERE id = ? AND status = 'packed'",
                             [f"{street}, {city}", order["id"]]).rowcount
    if not changed:
        return {"problem": f"The order is already {order['status']}. The address cannot be changed."}
    return {"done": True, "new_address": f"{street}, {city}"}


def start_return(order_id: str, reason: str, tool_context: ToolContext) -> dict:
    """Starts the return of an order. Safe to call twice: there is only one return for an order.

    Args:
        order_id: The number of the order, for example A-1042.
        reason: Why the customer sends it back, in one short sentence.
    """
    with connect() as db:
        order = _my_order(order_id, tool_context, db)
        if not order:
            return _not_found(order_id)
        if not order["delivered"]:
            return {"problem": f"The order is {order['status']}. A return starts after the delivery."}
        days = (_today() - date.fromisoformat(order["delivered"])).days
        if days > RETURN_DAYS:
            return {"problem": f"Delivered {days} days ago. A return is possible for {RETURN_DAYS} days.",
                    "help": "Be kind, but do not promise an exception."}
        db.execute("INSERT OR IGNORE INTO returns VALUES (?, ?, ?)",
                   [order["id"], reason, _today().isoformat()])
    return {"done": True, "order_id": order["id"], "next": "The label comes by mail today."}
