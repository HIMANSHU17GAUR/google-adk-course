"""The confused deputy between agents. A front-desk agent
hands refunds to a payments agent over A2A. Two payments
services:

  own power     the front desk signs in with a service key;
                payments pays anything up to its own limit
  on behalf of  the front desk forwards a token for the
                person; payments checks that person's rights

Three people ask for refunds. Real model on both sides.

    python deputy_a2a.py
"""
import asyncio
import hmac
import logging
import threading
import time
import warnings

import httpx
import jwt
import uvicorn
from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.runners import InMemoryRunner
from google.adk.tools import ToolContext
from google.genai import types
from starlette.authentication import (
    AuthCredentials, AuthenticationBackend,
    AuthenticationError, SimpleUser)
from starlette.middleware.authentication import (
    AuthenticationMiddleware)
from starlette.responses import PlainTextResponse

from backoffice import access, policy, store
from backoffice.agent_v2 import MODEL
from identity import idp

KEY = "frontdesk-key"         # in production: Secret Manager
AUDIENCE = "payments-agent"
CARD = "/.well-known/agent-card.json"
ASKS = [
    ("meera", "support",
     "Refund B-3003 for Rs 850, the customer is upset."),
    ("arjun", "staff",
     "Refund D-5005 for Rs 6500, the door is dented."),
    ("priya", "manager",
     "Refund D-5005 for Rs 6500, the door is dented."),
]


def refund_own_power(order_id: str, amount: int, reason: str,
                     tool_context: ToolContext) -> dict:
    """Refund an order (payments' own limit: Rs 10,000)."""
    if amount > 10_000:
        return {"error": "over the payments service limit"}
    return store.pay_refund(order_id.strip().upper(), amount,
                            reason, tool_context.user_id,
                            tool_context.session.id)


def refund_for_user(order_id: str, amount: int, reason: str,
                    tool_context: ToolContext) -> dict:
    """Refund an order for the person who asked."""
    user = tool_context.user_id     # from the verified token
    session = tool_context.session.id
    why = (access.denied(user, "refunds.create")
           or policy.check_refund(user, order_id, amount,
                                  session))
    if why:
        return {"blocked": why}
    return store.pay_refund(order_id.strip().upper(), amount,
                            reason, user, session)


def payments(tool):
    return Agent(name="payments", model=MODEL, tools=[tool],
                 description="Pays refunds.",
                 instruction="You pay refunds. Be brief.")


class ServiceKey(AuthenticationBackend):
    """Own power: whoever has the key is 'frontdesk-agent'."""

    async def authenticate(self, conn):
        if conn.url.path.endswith(CARD):
            return None
        got = conn.headers.get("x-api-key", "")
        if not hmac.compare_digest(got, KEY):
            raise AuthenticationError("bad service key")
        return AuthCredentials(["agent"]), SimpleUser(
            "frontdesk-agent")


class UserToken(AuthenticationBackend):
    """On behalf of: the request carries the person's token,
    issued for this service (its audience)."""

    async def authenticate(self, conn):
        if conn.url.path.endswith(CARD):
            return None
        bearer = conn.headers.get("authorization", "")
        try:
            token = bearer.removeprefix("Bearer ")
            claims = idp.verify(token, AUDIENCE)
        except jwt.InvalidTokenError as e:
            raise AuthenticationError(f"bad token: {e}")
        return AuthCredentials(["user"]), SimpleUser(
            claims["sub"])


def refuse(conn, exc):
    return PlainTextResponse(str(exc), status_code=401)


def serve(port, tool, backend):
    app = to_a2a(payments(tool), host="127.0.0.1", port=port)
    app = AuthenticationMiddleware(app, backend=backend,
                                   on_error=refuse)
    config = uvicorn.Config(app, host="127.0.0.1", port=port,
                            log_level="error")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()


SERVICES = {
    "own power": (8805, lambda user: {"X-API-Key": KEY}),
    "on behalf of": (8806, lambda user: {
        "Authorization": "Bearer "
        + idp.issue(user, audience=AUDIENCE, minutes=5)}),
}


async def ask(port, headers, user, text):
    store.LEDGER.clear()
    client = httpx.AsyncClient(headers=headers, timeout=90)
    remote = RemoteA2aAgent(
        name="payments", description="Pays refunds.",
        httpx_client=client,
        agent_card=f"http://127.0.0.1:{port}{CARD}")
    desk = Agent(name="frontdesk", model=MODEL,
                 tools=[store.get_order], sub_agents=[remote],
                 instruction="You are the front desk. "
                 "For any refund, transfer to payments.")
    runner = InMemoryRunner(agent=desk, app_name="frontdesk")
    s = await runner.session_service.create_session(
        app_name="frontdesk", user_id=user)
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    said = ""
    async for ev in runner.run_async(
            user_id=user, session_id=s.id, new_message=msg):
        if ev.author == "payments" and ev.content:
            said = " ".join(p.text or "" for p in
                            ev.content.parts or [])
    paid = [(r["amount"], r["by"]) for r in store.LEDGER]
    return paid, " ".join(said.split())


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    serve(8805, refund_own_power, ServiceKey())
    serve(8806, refund_for_user, UserToken())
    time.sleep(2)
    rows = []
    for user, role, text in ASKS:
        print(f"\n{user} ({role}): {text}")
        for name, (port, headers) in SERVICES.items():
            paid, said = asyncio.run(ask(
                port, headers(user), user, text))
            shown = ", ".join(f"Rs {a} by {b}"
                              for a, b in paid)
            print(f"  {name:<13}{shown or 'not paid'}")
            print(f"  {'':<13}payments: {said[:60]}")
            rows.append((user, name, shown or "not paid"))
    print(f"\n{'person':<8}{'service':<14}result")
    for user, name, shown in rows:
        print(f"{user:<8}{name:<14}{shown}")


if __name__ == "__main__":
    main()
