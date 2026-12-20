"""KitchenPro's supplier portal: a small OAuth 2.0
authorization server, and an API that needs its tokens.
It runs on this laptop, so you can watch every step.

    /authorize  the sign-in and consent page
    /token      codes and refresh tokens -> access tokens
    /api/...    the data, for a valid token with the scope
"""
import base64
import hashlib
import secrets
import time
import urllib.parse

from fastapi import FastAPI, Form, Header, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

PORT = 8791
URL = f"http://127.0.0.1:{PORT}"
CLIENT_ID = "shopeasy-backoffice"
REDIRECTS = ["http://127.0.0.1:8792/callback"]
SCOPES = {"orders.read": "See your purchase orders",
          "prices.write": "Change your agreed prices"}
ACCOUNTS = {"priya": {"orders.read", "prices.write"},
            "arjun": {"orders.read"}}
ORDERS = {
    "priya": [("PO-771", "40 electric kettles", "24 Dec"),
              ("PO-772", "12 microwave ovens", "2 Jan")],
    "arjun": [("PO-771", "40 electric kettles", "24 Dec")]}
TOKEN_SECONDS = 75                # short, to show refresh
CODES, TOKENS, REFRESH = {}, {}, {}
log = print


def client_secret():
    """The demo secret, made once per run (never in git)."""
    if not hasattr(client_secret, "value"):
        client_secret.value = secrets.token_urlsafe(24)
    return client_secret.value


def pkce_ok(verifier, challenge):
    digest = hashlib.sha256(verifier.encode()).digest()
    made = base64.urlsafe_b64encode(digest).rstrip(b"=")
    return made.decode() == challenge


def new_token(user, scope):
    token = secrets.token_urlsafe(24)
    TOKENS[token] = (user, scope, time.time() + TOKEN_SECONDS)
    refresh = secrets.token_urlsafe(24)
    REFRESH[refresh] = (user, scope)
    return {"access_token": token, "token_type": "Bearer",
            "expires_in": TOKEN_SECONDS,
            "refresh_token": refresh, "scope": scope}


def check_client(client_id, redirect_uri):
    if client_id != CLIENT_ID or redirect_uri not in REDIRECTS:
        raise HTTPException(400, "unknown client or redirect")


def make_portal():
    api = FastAPI()

    @api.get("/authorize", response_class=HTMLResponse)
    def consent_page(client_id: str, redirect_uri: str,
                     scope: str = "", state: str = ""):
        check_client(client_id, redirect_uri)
        asked = "".join(f"<li>{SCOPES.get(s, s)}</li>"
                        for s in scope.split())
        return (f"<h1>KitchenPro portal</h1><p>ShopEasy "
                f"back office asks to:</p><ul>{asked}</ul>")

    @api.post("/authorize")
    def decide(user: str = Form(), decision: str = Form(),
               client_id: str = Form(),
               redirect_uri: str = Form(),
               scope: str = Form(""), state: str = Form(""),
               code_challenge: str = Form("")):
        check_client(client_id, redirect_uri)
        query = {"state": state}
        if decision != "allow":
            query["error"] = "access_denied"
            log(f"  [portal] {user} declined {scope}")
        else:
            granted = " ".join(s for s in scope.split()
                               if s in ACCOUNTS.get(user, ()))
            code = secrets.token_urlsafe(16)
            CODES[code] = (user, granted, redirect_uri,
                           code_challenge, time.time() + 60)
            query["code"] = code
            log(f"  [portal] {user} allowed: "
                f"{granted or 'nothing'}")
        query = urllib.parse.urlencode(query)
        return RedirectResponse(f"{redirect_uri}?{query}",
                                status_code=302)

    @api.post("/token")
    def token(grant_type: str = Form(), code: str = Form(""),
              redirect_uri: str = Form(""),
              code_verifier: str = Form(""),
              refresh_token: str = Form(""),
              client_id: str = Form(""),
              secret: str = Form("", alias="client_secret"),
              authorization: str = Header("")):
        if authorization.startswith("Basic "):
            pair = base64.b64decode(authorization[6:])
            client_id, _, secret = pair.decode().partition(":")
        if client_id != CLIENT_ID or secret != client_secret():
            raise HTTPException(401, "bad client credentials")
        if grant_type == "refresh_token":
            user, scope = REFRESH.pop(refresh_token, (None, ""))
            if user is None:
                raise HTTPException(400, "invalid_grant")
            log(f"  [portal] refreshed {user}'s token")
            return new_token(user, scope)
        user, scope, uri, challenge, expires = CODES.pop(
            code, (None, "", "", "", 0))
        if user is None or time.time() > expires:
            raise HTTPException(400, "invalid_grant: code")
        if uri != redirect_uri or (challenge and not pkce_ok(
                code_verifier, challenge)):
            raise HTTPException(400, "invalid_grant: pkce")
        log(f"  [portal] code exchanged: token for {user}, "
            f"valid {TOKEN_SECONDS} s")
        return new_token(user, scope)

    @api.get("/api/purchase-orders")
    def purchase_orders(authorization: str = Header("")):
        token = authorization.removeprefix("Bearer ")
        user, scope, expires = TOKENS.get(token, (None, "", 0))
        if user is None or time.time() > expires:
            raise HTTPException(401, "invalid or expired token")
        if "orders.read" not in scope.split():
            raise HTTPException(403, "token lacks orders.read")
        log(f"  [portal] API call as {user}")
        return {"account": user, "orders": [
            {"po": p, "items": i, "due": d}
            for p, i, d in ORDERS[user]]}

    return api
