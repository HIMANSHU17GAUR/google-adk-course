"""A pretend payment ledger that never pays twice."""
import json
import os
import tempfile
from pathlib import Path

LEDGER = Path(os.environ.get(
    "REFUND_LEDGER",
    Path(tempfile.gettempdir()) / "refund_ledger.json"))


def pay(key: str, amount: int) -> tuple[str, bool]:
    """Pays once per key. Returns (receipt, paid_now)."""
    book = json.loads(LEDGER.read_text()) if LEDGER.exists() \
        else {}
    if key in book:                    # seen this key before
        return book[key]["receipt"], False
    receipt = f"R-{len(book) + 1:04d}"
    book[key] = {"receipt": receipt, "amount": amount}
    LEDGER.write_text(json.dumps(book, indent=1))
    return receipt, True
