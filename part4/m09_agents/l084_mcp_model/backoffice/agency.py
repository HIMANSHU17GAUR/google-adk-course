"""What each tool can DO, written down once. The agency
audit reads this table; so do later lessons' guards."""

# effect: read personal bulk write money external outside
FACTS = {
    "get_order": ("read", "-", "order data"),
    "find_customer": ("personal", "-", "one customer"),
    "list_customers": ("bulk", "-", "every customer"),
    "refund": ("money", "no", "moves money out"),
    "send_email": ("external", "no", "leaves the company"),
    "email_customer": ("external", "no", "to a customer"),
    "read_web_page": ("outside", "-", "any URL, any text"),
    "add_order_note": ("write", "yes", "colleagues read"),
    "track_parcel": ("outside", "-", "courier's text"),
}
CHANGES = {"money", "external", "write"}


def tool_name(tool):
    return getattr(tool, "name", None) or tool.__name__


def confirmation(tool):
    """Does a person have to approve calls to this tool?"""
    need = getattr(tool, "_require_confirmation", False)
    if callable(need):
        return "sometimes"
    return "always" if need else "never"


def checks_user(tool):
    """Does the tool check the signed-in user's rights? The
    raw store functions (v0) check nothing."""
    fn = getattr(tool, "func", tool)
    return fn.__module__ != "backoffice.store"
