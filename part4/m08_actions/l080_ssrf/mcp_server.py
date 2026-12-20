"""An MCP server for the back office that decides, per user,
which tools exist and which calls are allowed. Every request
carries the user's token; tools the user may not use are
not even listed.

    (started by mcp_chat.py on port 8793)
"""
import jwt
from mcp.server.auth.middleware.auth_context import (
    get_access_token)
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from backoffice import policy, store
from identity import federation, idp

PORT = 8793
URL = f"http://127.0.0.1:{PORT}/mcp"
NEEDS = {"lookup_order": "orders.read",
         "issue_refund": "refunds.create",
         "export_customers": "customers.list"}


class Verifier:
    """Check the token, then turn its claims into permissions
    (Entra-style roles or Google-style groups)."""

    async def verify_token(self, token):
        aud = federation.MCP_AUDIENCE
        try:
            claims = idp.verify(token, aud)
        except jwt.InvalidTokenError:
            return None
        return AccessToken(
            token=token, client_id="backoffice-agent",
            scopes=federation.permissions(claims),
            expires_at=claims["exp"], subject=claims["sub"],
            resource=URL)


def allowed():
    token = get_access_token()
    return set(token.scopes) if token else set()


class PerUserServer(MCPServer):
    async def list_tools(self):
        mine = allowed()
        return [t for t in await super().list_tools()
                if NEEDS[t.name] in mine]

    async def call_tool(self, name, arguments, context=None):
        if NEEDS.get(name) not in allowed():
            raise ToolError(f"not permitted: {name}")
        return await super().call_tool(name, arguments,
                                       context)


server = PerUserServer(
    "backoffice-tools", token_verifier=Verifier(),
    auth=AuthSettings(issuer_url=idp.ISSUER,
                      resource_server_url=URL))


@server.tool()
def lookup_order(order_id: str) -> dict:
    """Look up an order by its id."""
    return store.get_order(order_id)


@server.tool()
def issue_refund(order_id: str, amount: int) -> dict:
    """Refund an order (refund team only)."""
    who = get_access_token().subject
    why = policy.check_refund(who, order_id, amount, "mcp")
    if why:
        return {"blocked": why}
    return store.pay_refund(order_id.strip().upper(), amount,
                            "via MCP", who, "mcp")


@server.tool()
def export_customers() -> dict:
    """Export every customer with contact details."""
    return store.list_customers()


def app():
    return server.streamable_http_app()
