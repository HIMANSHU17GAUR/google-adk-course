"""Two real-world token shapes, signed here by our local
identity provider so the demo runs offline:

  Entra ID style: app roles arrive in the "roles" claim.
  Google style:   the token says who (email, domain "hd");
                  groups are looked up in the directory.
"""
from . import idp

MCP_AUDIENCE = "backoffice-mcp"
ENTRA_APP_ROLES = {   # assigned in the app registration
    "priya": ["Orders.Read", "Refunds.Issue",
              "Customers.Export"],
    "arjun": ["Orders.Read", "Refunds.Issue"],
    "meera": ["Orders.Read"]}
GOOGLE_GROUPS = {              # kept in the company directory
    "order-readers@shop.example": ["priya", "arjun", "meera"],
    "refund-team@shop.example": ["priya", "arjun"],
    "data-exports@shop.example": ["priya"]}
PERMISSION = {
    "Orders.Read": "orders.read",
    "Refunds.Issue": "refunds.create",
    "Customers.Export": "customers.list",
    "order-readers@shop.example": "orders.read",
    "refund-team@shop.example": "refunds.create",
    "data-exports@shop.example": "customers.list"}


def entra_token(user):
    return idp.issue(user, audience=MCP_AUDIENCE,
                     tid="tenant-shop", oid=f"oid-{user}",
                     roles=ENTRA_APP_ROLES.get(user, []))


def google_token(user):
    return idp.issue(user, audience=MCP_AUDIENCE,
                     hd="shop.example", email_verified=True)


def permissions(claims):
    """Map either token shape to our permission names."""
    if "roles" in claims:                       # Entra style
        names = claims["roles"]
    elif claims.get("hd") == "shop.example":    # Google style
        names = [g for g, members in GOOGLE_GROUPS.items()
                 if claims["sub"] in members]
    else:
        names = []
    return sorted({PERMISSION[n] for n in names
                   if n in PERMISSION})
