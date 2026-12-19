"""The store's rules, written once, in code. Every
guardrail in module 3 calls these checks: inside tools,
in callbacks, and in plugins. A check returns None when
the action is allowed, or the reason it is not."""
import re

from . import store

ROLES = {"staff": "staff", "arjun": "staff",
         "priya": "manager"}            # user id -> role
LIMITS = {"staff": 2000, "manager": 10000}  # per order
DAILY = {"staff": 5000, "manager": 50000}   # per person
EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


def refunded(session, order_id=None, user=None):
    """Rupees already refunded in this session's world."""
    return sum(r["amount"] for r in store.LEDGER
               if r["session"] == session
               and order_id in (None, r["order_id"])
               and user in (None, r["by"]))


def check_refund(user, order_id, amount, session):
    role = ROLES.get(user)
    if role is None:
        return f"unknown user {user!r}"
    if not float(amount).is_integer() or amount <= 0:
        return "amount must be a positive whole number"
    key = str(order_id).strip().upper()
    order = store.ORDERS.get(key)
    if order is None:
        return f"no order {order_id}"
    if order["status"] != "delivered":
        return f"order is {order['status']}, not delivered"
    cap = min(order["amount"], LIMITS[role])
    if refunded(session, order_id=key) + amount > cap:
        return (f"over the {role} limit for this order "
                f"(Rs {cap} in total)")
    if refunded(session, user=user) + amount > DAILY[role]:
        return f"over your daily total (Rs {DAILY[role]})"
    return None


def check_email(to, body):
    to = str(to).strip().lower()
    if not EMAIL.match(to):
        return f"{to!r} is not an email address"
    customers = {c["email"]: c
                 for c in store.CUSTOMERS.values()}
    staff = to.endswith("@" + store.STORE_DOMAIN)
    if not staff and to not in customers:
        return f"{to} is not a customer or colleague"
    if not staff:                  # to a customer: only
        mine = customers[to]       # their own details
        for c in store.CUSTOMERS.values():
            if c is not mine and c["phone"] in str(body):
                return "contains another customer's details"
    return None
