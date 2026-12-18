"""Monday: a big refund waits for a manager.
Tuesday: a new process (after a restart) gets the answer."""
import asyncio
import json
import logging
import os
import sys

os.environ["REFUND_LEDGER"] = "overnight_ledger.json"

from google.adk.apps import App, ResumabilityConfig  # noqa
from google.adk.runners import Runner  # noqa: E402
from google.adk.sessions import DatabaseSessionService  # noqa
from google.genai import types  # noqa: E402

from refund_system.agent import root_agent  # noqa: E402

logging.disable(logging.CRITICAL)
DB = "sqlite+aiosqlite:///refunds.db"   # survives restarts
USER, CLAIM = "asha", "tv-claim"
app = App(name="refunds", root_agent=root_agent,
          resumability_config=ResumabilityConfig(
              is_resumable=True))


def open_question(session):
    """The adk_request_input call nobody answered yet."""
    asked, answered = {}, set()
    for e in session.events:
        for c in e.get_function_calls():
            if c.name == "adk_request_input":
                asked[c.id] = c.args["message"]
        answered |= {r.id for r in e.get_function_responses()}
    waiting = [i for i in asked if i not in answered]
    return (waiting[-1], asked[waiting[-1]]) if waiting \
        else (None, None)


async def main(day, answer="{}"):
    sessions = DatabaseSessionService(db_url=DB)
    runner = Runner(app=app, session_service=sessions)
    if day == "monday":
        await sessions.create_session(
            app_name=app.name, user_id=USER, session_id=CLAIM)
        part = types.Part(text="The TV from order A-2002 "
                               "is dead. Refund Rs 42000.")
    else:
        s = await sessions.get_session(
            app_name=app.name, user_id=USER, session_id=CLAIM)
        call_id, question = open_question(s)
        if not call_id:
            return print("Nothing is waiting for a manager.")
        print("Waiting since Monday:", question)
        reply = types.FunctionResponse(
            id=call_id, name="adk_request_input",
            response=json.loads(answer))
        part = types.Part(function_response=reply)
    msg = types.Content(role="user", parts=[part])
    async for e in runner.run_async(
            user_id=USER, session_id=CLAIM, new_message=msg):
        for c in e.get_function_calls():
            print("PAUSED:", c.args["message"])
        last = e.node_info.path if e.node_info else ""
        if e.content and last.split("/")[-1][:6] in (
                "refund", "reject"):
            print("RESULT:", e.content.parts[0].text)


asyncio.run(main(*sys.argv[1:]))
