"""OAuth 2.0 authorization code flow with PKCE, one step at
a time, with nothing hidden: what the app sends, what comes
back. No ADK here; the next lesson lets ADK do it.

    python oauth_walkthrough.py
"""
import base64
import hashlib
import secrets
import threading
import time
import urllib.parse

import httpx
import uvicorn

from oauth import portal


def short(value, n=10):
    return value[:n] + "..." if len(value) > n else value


def step(n, title):
    print(f"\n{n}. {title}")


def start():
    config = uvicorn.Config(
        portal.make_portal(), port=portal.PORT,
        log_level="warning")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()
    time.sleep(1.5)


def main():
    start()
    step(1, "the app makes a PKCE secret and a state value")
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(
        verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(12)
    print(f"   verifier {short(verifier)} (kept by the app)")
    print(f"   challenge {short(challenge)} (in the link)")

    step(2, "the app sends the user to /authorize")
    params = {"response_type": "code",
              "client_id": portal.CLIENT_ID,
              "redirect_uri": portal.REDIRECTS[0],
              "scope": "orders.read", "state": state,
              "code_challenge": challenge,
              "code_challenge_method": "S256"}
    for k, v in params.items():
        print(f"   {k:<22}{short(v, 34)}")

    step(3, "priya signs in at the portal and allows it")
    r = httpx.post(f"{portal.URL}/authorize", data={
        "user": "priya", "decision": "allow", **params})
    back = urllib.parse.urlsplit(r.headers["location"])
    got = dict(urllib.parse.parse_qsl(back.query))
    print(f"   redirect to {back.netloc}{back.path}")
    print(f"   code {short(got['code'])}  state matches: "
          f"{got['state'] == state}")

    step(4, "the app swaps the code for tokens (server side)")
    auth = (portal.CLIENT_ID, portal.client_secret())
    form = {"grant_type": "authorization_code",
            "code": got["code"],
            "redirect_uri": portal.REDIRECTS[0],
            "code_verifier": verifier}
    tokens = httpx.post(f"{portal.URL}/token", data=form,
                        auth=auth).json()
    print(f"   access_token {short(tokens['access_token'])}"
          f"  expires_in {tokens['expires_in']} s")
    print(f"   refresh_token {short(tokens['refresh_token'])}"
          f"  scope {tokens['scope']}")

    step(5, "the same code again (a stolen code is useless)")
    again = httpx.post(f"{portal.URL}/token", data=form,
                       auth=auth)
    print(f"   HTTP {again.status_code} "
          f"{again.json()['detail']}")

    step(6, "call the API with the access token")
    api = httpx.get(f"{portal.URL}/api/purchase-orders",
                    headers={"Authorization": "Bearer "
                             + tokens["access_token"]})
    first = api.json()["orders"][0]
    print(f"   HTTP {api.status_code} {first}")

    step(7, "refresh: a new access token, no user involved")
    new = httpx.post(f"{portal.URL}/token", auth=auth, data={
        "grant_type": "refresh_token",
        "refresh_token": tokens["refresh_token"]}).json()
    print(f"   new access_token {short(new['access_token'])}")


if __name__ == "__main__":
    main()
