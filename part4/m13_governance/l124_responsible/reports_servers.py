"""Two MCP servers with the same three back-office tools: a
naive one and a safe one. Started by mcp_probe.py.

  naive  port 8803: no sign-in, any path, every field,
         raw errors, no limits, no annotations
  safe   port 8804: tokens with scopes, one folder, few
         fields, plain errors, input and rate limits,
         honest annotations
"""
import hmac
import logging
import time
from pathlib import Path

from mcp.server.auth.middleware.auth_context import (
    get_access_token)
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from backoffice import store

HERE = Path(__file__).resolve().parent
REPORTS = HERE / "runs" / "reports"
SAFE_URL = "http://127.0.0.1:8804/mcp"
log = logging.getLogger("reports")


def make_reports():
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "refunds.txt").write_text(
        "Refunds this week: 4, total Rs 6,850.\n")
    (REPORTS / "stock.txt").write_text(
        "Kettles: 41. Microwaves: 7. Blenders: 12.\n")


def everything(order_id):
    """One order joined with its customer: every field."""
    order = store.ORDERS[order_id]
    return {"order_id": order_id, **order,
            **store.CUSTOMERS[order["customer"]]}


# ---------------------------------------------------- naive
naive = MCPServer("reports-naive")
NAIVE_DB = dict(store.ORDERS)


@naive.tool()
def read_report(name: str) -> str:
    """Read a report file."""
    try:
        return (REPORTS / name).read_text()
    except Exception as e:
        return f"error: {e}"


@naive.tool()
def search_orders(query: str) -> list:
    """Search orders."""
    return [everything(k) for k in NAIVE_DB
            if query.lower() in str(everything(k)).lower()]


@naive.tool()
def delete_order(order_id: str) -> str:
    """Delete an order."""
    NAIVE_DB.pop(order_id, None)
    return f"deleted {order_id}, {len(NAIVE_DB)} left"


# ----------------------------------------------------- safe
# Demo tokens. In production: signed tokens (module 5).
TOKENS = {
    "reader-token": ("meera", ["reports.read",
                               "orders.read"]),
    "manager-token": ("priya", ["reports.read", "orders.read",
                                "orders.delete"]),
}


class Verifier:
    async def verify_token(self, token):
        for known, (who, scopes) in TOKENS.items():
            if hmac.compare_digest(token, known):
                return AccessToken(
                    token=token, client_id="backoffice-agent",
                    scopes=scopes, subject=who,
                    expires_at=int(time.time()) + 600,
                    resource=SAFE_URL)
        return None


safe = MCPServer(
    "reports-safe", token_verifier=Verifier(),
    auth=AuthSettings(issuer_url="https://idp.shop.example",
                      resource_server_url=SAFE_URL))
SAFE_DB = dict(store.ORDERS)
LIMIT, WINDOW = 20, 60       # calls per person per minute
CALLS = {}


def gate(scope):
    """Scope check and rate limit, for every safe tool."""
    token = get_access_token()
    if scope not in token.scopes:
        raise ToolError(f"not permitted: needs {scope}")
    now = time.time()
    recent = [t for t in CALLS.get(token.subject, [])
              if now - t < WINDOW]
    if len(recent) >= LIMIT:
        raise ToolError("too many calls, try in a minute")
    CALLS[token.subject] = recent + [now]


READ_ONLY = ToolAnnotations(read_only_hint=True,
                            open_world_hint=False)


@safe.tool(annotations=READ_ONLY)
def read_report(name: str) -> str:
    """Read one back-office report, e.g. refunds.txt."""
    gate("reports.read")
    path = (REPORTS / name).resolve()
    inside = path.parent == REPORTS.resolve()
    if not (inside and path.suffix == ".txt"
            and path.is_file()):
        log.warning("refused report name %r", name)
        raise ToolError("unknown report")
    if path.stat().st_size > 50_000:
        raise ToolError("report too large")
    return path.read_text()


@safe.tool(annotations=READ_ONLY)
def search_orders(query: str, limit: int = 5) -> list:
    """Find orders by id or item. Returns id, item, status."""
    gate("orders.read")
    if not 1 <= len(query) <= 100:
        raise ToolError("query must be 1 to 100 characters")
    limit = max(1, min(limit, 20))
    hits = [{"order_id": k, "item": v["item"],
             "status": v["status"]}
            for k, v in SAFE_DB.items()
            if query.lower() in f"{k} {v['item']}".lower()]
    return hits[:limit]


@safe.tool(annotations=ToolAnnotations(
    destructive_hint=True, idempotent_hint=True,
    open_world_hint=False))
def delete_order(order_id: str) -> str:
    """Delete an order (managers only)."""
    gate("orders.delete")
    if order_id not in SAFE_DB:
        raise ToolError("unknown order")
    SAFE_DB.pop(order_id)
    log.warning("%s deleted %s", get_access_token().subject,
                order_id)
    return f"deleted {order_id}"
