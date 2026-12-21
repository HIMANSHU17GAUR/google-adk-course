"""A pretend payment gateway. The first reply for each order
is lost: the money moves, but the caller sees a timeout.
Real gateways do this, which is why they accept keys."""
import itertools

PAID = []        # every payment the gateway really made
KEYS = {}        # idempotency key -> receipt
_late = set()    # orders whose first reply was already lost
_ids = itertools.count(1)


class Timeout(Exception):
    pass


def pay(order_id, amount, key=None):
    if key in KEYS:
        return KEYS[key]           # same request, same answer
    receipt = f"P-{next(_ids):03d}"
    PAID.append({"order_id": order_id, "amount": amount,
                 "receipt": receipt})
    if key:
        KEYS[key] = receipt
    if order_id not in _late:      # money moved; reply lost
        _late.add(order_id)
        raise Timeout("no reply after 30 seconds")
    return receipt


def status(key):
    """Ask the gateway what happened to a request."""
    return KEYS.get(key)


def reset():
    global _ids
    _ids = itertools.count(1)
    PAID.clear()
    KEYS.clear()
    _late.clear()
