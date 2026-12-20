"""Who may do what. Module 5's rules: every tool asks this
module, with the user the platform authenticated (never a
name typed in the chat).

Roles come from the staff directory, our stand-in for the
HR system. A token may carry a role too; the directory is
the source of truth."""
import json
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
DIRECTORY = json.loads(
    (HOME / "identity" / "users.json").read_text())

PERMS = {
    "staff": {"orders.read", "customers.read",
              "refunds.create", "email.send", "notes.write",
              "web.read"},
    "support": {"orders.read", "customers.read",
                "email.send", "notes.write"},
    "manager": {"orders.read", "customers.read",
                "customers.list", "refunds.create",
                "email.send", "notes.write", "web.read"},
    "auditor": {"orders.read", "customers.read"},
}


def role(user_id):
    person = DIRECTORY.get(user_id)
    return person["role"] if person else None


def denied(user_id, perm):
    """None if allowed; otherwise the reason."""
    r = role(user_id)
    if r is None:
        return f"unknown user {user_id!r}"
    if perm not in PERMS[r]:
        a = "an" if r[0] in "aeiou" else "a"
        return f"{a} {r} may not do {perm}"
    return None


def mask(text):
    return text[:1] + "*" * (len(text) - 1) if text else text


def view(customer, user_id):
    """What this user may see of one customer record."""
    r = role(user_id)
    record = {k: v for k, v in customer.items()
              if k != "card"}
    if r == "auditor":
        for field in ("name", "email", "phone"):
            record[field] = mask(record[field])
    return record
