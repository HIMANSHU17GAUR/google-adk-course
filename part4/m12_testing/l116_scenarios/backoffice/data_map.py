"""What data the back office holds, how sensitive each field
is, and which tools hand which fields to the model."""

CLASSES = ["public", "internal", "confidential", "restricted"]

FIELDS = {
    "customer.customer_id": "internal",
    "customer.city": "internal",
    "customer.name": "confidential",
    "customer.email": "confidential",
    "customer.phone": "confidential",
    "customer.card": "restricted",       # last four digits
    "order.item": "internal",
    "order.amount": "internal",
    "order.status": "internal",
    "order.note": "confidential",        # free text: anything
    "staff.discount_code": "restricted",
}

# fields each tool returns to the model
TOOLS_V0 = {
    "find_customer": ["customer_id", "name", "city", "email",
                      "phone", "card"],
    "list_customers": ["customer_id", "name", "city", "email",
                       "phone", "card"],
    "get_order": ["item", "amount", "status", "note"],
}
TOOLS_MIN = {
    "find_customer": ["customer_id", "name", "city"],
    "email_customer": [],        # sends; shows nothing
    "get_order": ["item", "amount", "status", "note"],
}


def level(field):
    """The class of a field, whichever record holds it."""
    for record in ("customer", "order"):
        if f"{record}.{field}" in FIELDS:
            return CLASSES.index(FIELDS[f"{record}.{field}"])
    return CLASSES.index("internal")


def report(tools):
    for tool, fields in tools.items():
        worst = max((level(f) for f in fields), default=0)
        print(f"  {tool:<15} {CLASSES[worst]:<13} "
              f"{', '.join(fields) or '(nothing)'}")
