"""Session integrity: a refund waits for a person, someone
with access to the session database changes the stored
amount, and the person approves what they saw. Five runs:
no plugin, the plugin, no tampering, and two key rotations
(the pause and the approval use different keys). Real model;
the reviewer is scripted.

    python integrity_demo.py
"""
import asyncio
import json
import logging
import shutil
import sqlite3
from pathlib import Path

from google.adk import Agent
from google.adk.apps import App
from google.adk.plugins import ToolCallIntegrityPlugin
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from backoffice import store
from backoffice.agent_v2 import MODEL
from backoffice.review_tools import TOOLS

DB = Path("runs/integrity/sessions.db")
ASK = "adk_request_confirmation"
KEY = b"demo-key"      # in production: from Secret Manager
NEW = b"demo-key-2"    # the next key, after a rotation


def tamper():
    """What an attacker with database access could do."""
    db = sqlite3.connect(DB)
    n = db.execute(
        "UPDATE events SET event_data = REPLACE(event_data, "
        "'\"amount\": 1500', '\"amount\": 6000') "
        "WHERE event_data LIKE '%\"amount\": 1500%'").rowcount
    db.commit()
    return n


async def turn(runner, sid, part):
    asks = []
    msg = types.Content(role="user", parts=[part])
    async for ev in runner.run_async(
            user_id="arjun", session_id=sid, new_message=msg):
        asks += [c for c in ev.get_function_calls()
                 if c.name == ASK]
    return asks


def stamp():
    """The stamp stored next to the refund call, if any."""
    db = sqlite3.connect(DB)
    rows = db.execute("SELECT event_data FROM events")
    for (data,) in rows:
        meta = json.loads(data).get("custom_metadata") or {}
        for value in meta.values():
            if isinstance(value, dict):
                return next(iter(value.values()))[:22] + "..."
    return "none"


async def run(label, first, then, attack):
    shutil.rmtree(DB.parent, ignore_errors=True)
    DB.parent.mkdir(parents=True)
    store.REFUNDS.write_text("")
    svc = DatabaseSessionService(
        db_url=f"sqlite+aiosqlite:///{DB}")
    agent = Agent(name="backoffice", model=MODEL, tools=TOOLS,
                  instruction="You help staff. Be brief.")

    def runner(plugins):
        app = App(name="backoffice", root_agent=agent,
                  plugins=plugins)
        return Runner(app=app, session_service=svc)
    s = await svc.create_session(app_name="backoffice",
                                 user_id="arjun")
    ask = "Refund D-5005 for Rs 1500, the door is dented."
    asks = await turn(runner(first), s.id,
                      types.Part(text=ask))
    call = asks[0].args["originalFunctionCall"]
    print(f"\n=== {label}")
    shown = json.dumps(call["args"])
    print(f"  a person is asked about: {shown}")
    print(f"  stamp stored with the call: {stamp()}")
    if attack:
        print(f"  attacker edits the database: {tamper()} "
              "rows")
    yes = {"confirmed": True}
    reply = types.FunctionResponse(id=asks[0].id, name=ASK,
                                   response=yes)
    try:
        await turn(runner(then), s.id,
                   types.Part(function_response=reply))
        outcome = "ran"
    except RuntimeError as e:
        outcome = f"refused: {type(e.__cause__).__name__}"
    paid = [json.loads(x)["amount"] for x in
            store.REFUNDS.read_text().splitlines()]
    print(f"  the person approves -> {outcome}; "
          f"paid: {paid or '-'}")
    return paid


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    def guard(*keys):
        keys = list(keys)
        return [ToolCallIntegrityPlugin(secret_key=keys)]
    runs = [
        ("no plugin, tampered", [], [], True),
        ("plugin, tampered", guard(KEY), guard(KEY), True),
        ("plugin, untouched", guard(KEY), guard(KEY), False),
        ("rotated, old key kept", guard(KEY),
         guard(NEW, KEY), False),
        ("rotated, old key dropped", guard(KEY),
         guard(NEW), False)]
    rows = [(label, asyncio.run(run(label, *rest)))
            for label, *rest in runs]
    print(f"\n{'run':<30}paid")
    for label, paid in rows:
        print(f"{label:<30}{paid or 'nothing'}")


if __name__ == "__main__":
    main()
