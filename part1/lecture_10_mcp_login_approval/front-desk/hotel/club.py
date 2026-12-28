"""An invented bonus club for travellers. Each guest has an account here, and it does not belong to the hotel."""

import os
import secrets
import time
from urllib.parse import urlencode

import uvicorn
from fastapi import FastAPI, Form, Header, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

APP = {"hotel-blue-door": "secret-of-the-hotel"}       # the club knows our app
POINTS = {"ines": 2400, "omar": 150}
codes, tokens, renewals = {}, {}, {}                   # what the club has given out
SECONDS = int(os.environ.get("KEY_SECONDS", 3600))     # how long a key lives
app = FastAPI(title="Sunny Miles", servers=[{"url": "http://127.0.0.1:8903"}])

PAGE = """<title>Sunny Miles</title><body style="font:20px system-ui;background:#fff7e6;display:grid;place-items:center;
height:90vh"><form method=post style="background:white;padding:44px 56px;border-radius:20px;box-shadow:0 8px 40px #0002">
<h1 style="margin:0">&#9728; Sunny Miles</h1><p>You are logged in as <b>Ines</b>.<p><b>Hotel Blue Door</b> would like to:
<ul><li>{scopes}</ul><p style="color:#666">It does not see your password.</p>
<input type=hidden name=query value="{query}"><button name=answer value=allow style="font:600 20px system-ui;
padding:12px 34px;background:#0a7d4f;color:white;border:0;border-radius:10px">Allow</button>&emsp;
<button name=answer value=no style="font:20px system-ui;padding:12px 26px;border:0;border-radius:10px">No</button></form>"""


@app.get("/allow", include_in_schema=False)
def allow_page(scope: str, redirect_uri: str, state: str):
    query = urlencode({"scope": scope, "redirect_uri": redirect_uri, "state": state})
    return HTMLResponse(PAGE.format(scopes={"points:read": "see your points"}.get(scope, scope), query=query))


@app.post("/allow", include_in_schema=False)
def answer(scope: str, redirect_uri: str, state: str, answer: str = Form()):
    if answer != "allow":
        return RedirectResponse(f"{redirect_uri}?{urlencode({'error': 'access_denied', 'state': state})}", 303)
    code = secrets.token_urlsafe(12)
    codes[code] = {"person": "ines", "scope": scope}
    return RedirectResponse(f"{redirect_uri}?{urlencode({'code': code, 'state': state})}", 303)


def new_key(who: dict) -> dict:
    key, renew = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    tokens[key] = who | {"until": time.time() + SECONDS}
    renewals[renew] = who
    return {"access_token": key, "refresh_token": renew, "token_type": "Bearer", "expires_in": SECONDS}


@app.post("/token", include_in_schema=False)
def token(grant_type: str = Form(), code: str = Form(""), refresh_token: str = Form(""),
          client_id: str = Form(""), client_secret: str = Form("")):
    if APP.get(client_id) != client_secret:
        return JSONResponse({"error": "invalid_client"}, 401)
    if grant_type == "authorization_code" and code in codes:
        who = codes.pop(code)                          # one code works only once
    elif grant_type == "refresh_token" and refresh_token in renewals:
        who = renewals.pop(refresh_token)
    elif grant_type == "client_credentials":
        who = {"person": client_id, "scope": "partners:read"}      # the app itself, no person
    else:
        return JSONResponse({"error": "invalid_grant"}, 400)
    print(f"club: a new key for {who['person']} ({grant_type})", flush=True)
    return new_key(who)


def owner_of(authorization: str, scope: str) -> str:
    owner = tokens.get(authorization.removeprefix("Bearer "))
    if not owner or owner["until"] < time.time():
        raise HTTPException(401, "please log in")
    if owner["scope"] != scope:
        raise HTTPException(403, "this key may not do that")
    return owner["person"]


@app.get("/points", operation_id="myPoints", summary="Shows how many bonus points the guest has.")
def my_points(authorization: str = Header("", include_in_schema=False)):
    person = owner_of(authorization, "points:read")
    return {"guest": person, "points": POINTS[person]}


@app.get("/partner", operation_id="partnerOffers", summary="Shows the offers for partner hotels.")
def partner_offers(authorization: str = Header("", include_in_schema=False)):
    owner_of(authorization, "partners:read")
    return [{"offer": "double points in January"}, {"offer": "a free breakfast from 2,000 points"}]


if __name__ == "__main__":
    uvicorn.run(app, port=8903, log_level="warning")
