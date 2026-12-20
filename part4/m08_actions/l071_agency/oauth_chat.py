"""The app's side of ADK's OAuth flow. When a tool needs the
user's permission, ADK sends an adk_request_credential call;
the app takes the user to the consent page, and returns the
redirect it got back. The portal runs on this laptop.

    python oauth_chat.py priya                  (allows)
    python oauth_chat.py priya --deny           (declines)
    python oauth_chat.py priya --store session  (tokens in
                                                 the session)
    python oauth_chat.py priya --store vault    (encrypted)
"""
import argparse
import asyncio
import logging
import threading
import time
import urllib.parse

import httpx
import uvicorn
from google.adk.auth.auth_tool import AuthConfig
from google.adk.auth.credential_service import (
    in_memory_credential_service as mem,
    session_state_credential_service as in_session)
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from backoffice import vault
from oauth import portal
from scoreboard import load_app

ASK = "adk_request_credential"


def start_portal():
    config = uvicorn.Config(
        portal.make_portal(), port=portal.PORT,
        log_level="warning")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()
    time.sleep(1.5)


def browser(auth_uri, user, allow):
    """Stands in for the user's browser: open the consent
    page, choose, and come back with the redirect."""
    query = urllib.parse.urlsplit(auth_uri).query
    q = dict(urllib.parse.parse_qsl(query))
    httpx.get(auth_uri)                    # the consent page
    print(f"  [browser] {user} opens the portal: it asks for "
          f"{q.get('scope')}; {user} chooses "
          f"{'Allow' if allow else 'Deny'}")
    form = {"user": user, "decision": "allow" if allow
            else "deny", "client_id": q["client_id"],
            "redirect_uri": q["redirect_uri"],
            "scope": q.get("scope", ""), "state": q["state"],
            "code_challenge": q.get("code_challenge", "")}
    r = httpx.post(f"{portal.URL}/authorize", data=form)
    return r.headers["location"]


def answer(fc, cfg):
    """The app returns the redirect to ADK."""
    data = cfg.model_dump(exclude_none=True, by_alias=True)
    return types.Content(role="user", parts=[types.Part(
        function_response=types.FunctionResponse(
            id=fc.id, name=ASK, response=data))])


async def turn(runner, user, sid, text, allow=True):
    print(f"{user}: {text}")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    while msg:
        asks, reply = [], ""
        async for ev in runner.run_async(
                user_id=user, session_id=sid,
                new_message=msg):
            for fc in ev.get_function_calls():
                if fc.name == ASK:
                    asks.append(fc)
                else:
                    print(f"  tool: {fc.name}")
            if ev.is_final_response() and ev.content:
                reply = " ".join(
                    p.text for p in ev.content.parts
                    if p.text and not p.thought)
        msg = None
        if asks:
            fc = asks[0]
            raw = fc.args.get("authConfig") or fc.args.get(
                "auth_config")
            cfg = AuthConfig.model_validate(raw)
            oauth2 = cfg.exchanged_auth_credential.oauth2
            print("  [app] ADK asks for the user's consent")
            back = browser(oauth2.auth_uri, user, allow)
            if not allow:
                print("  [app] no consent: nothing goes back")
                return
            oauth2.auth_response_uri = back
            msg = answer(fc, cfg)
        elif reply:
            print(f"agent: {reply}\n")


async def stored_tokens(runner, user, sid, store):
    """Where the tokens are now (shortened on screen)."""
    if store == "vault":
        for key, blob in vault.rows().items():
            print(f"  vault.json {key}:\n    {blob[:44]}...")
        print(f"  readable only with {vault.KEY.name}")
        return
    if store == "session":
        s = await runner.session_service.get_session(
            app_name="backoffice", user_id=user, session_id=sid)
        found = s.state.items()
        where = "session state"
    else:
        bucket = runner.credential_service._credentials
        found = bucket.get("backoffice", {}).get(user, {})
        found = found.items()
        where = "credential service (memory)"
    for key, value in found:
        if hasattr(value, "model_dump"):
            value = value.model_dump()
        cred = value.get("exchanged_auth_credential", value) \
            if isinstance(value, dict) else {}
        o = (cred or {}).get("oauth2") or {}
        if o.get("access_token"):
            print(f"  {where}: access_token="
                  f"{o['access_token'][:6]}..., refresh_token="
                  f"{(o.get('refresh_token') or '')[:6]}...")


async def main(user, allow, store):
    start_portal()
    if store == "vault":
        vault.forget(user)                  # a fresh start
    service = {
        "memory": mem.InMemoryCredentialService,
        "session":
            in_session.SessionStateCredentialService,
        "vault": vault.VaultCredentialService}[store]()
    runner = Runner(app=load_app("portal"),
                    session_service=InMemorySessionService(),
                    credential_service=service)
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id=user)
    await turn(runner, user, s.id, "Show my open purchase "
               "orders on the KitchenPro portal.", allow)
    if not allow:
        return
    await turn(runner, user, s.id, "Check the portal again: "
               "is PO-771 still open?")
    wait = portal.TOKEN_SECONDS - 60 + 5
    print(f"[app] waiting {wait} s: the token is now within a "
          "minute of expiry\n")
    time.sleep(wait)
    await turn(runner, user, s.id,
               "Check the portal once more for new orders.")
    print("where the tokens are kept:")
    await stored_tokens(runner, user, s.id, store)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("user", choices=sorted(portal.ACCOUNTS))
    p.add_argument("--deny", action="store_true")
    p.add_argument("--store", default="memory",
                   choices=["memory", "session", "vault"])
    a = p.parse_args()
    logging.disable(logging.WARNING)
    asyncio.run(main(a.user, not a.deny, a.store))
