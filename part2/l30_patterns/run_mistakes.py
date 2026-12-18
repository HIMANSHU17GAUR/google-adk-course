"""Runs each broken workflow and prints ADK's answer."""
import asyncio
import logging
import os
import textwrap
import warnings

from google.adk.runners import Runner
from google.adk.sessions import (DatabaseSessionService,
                                 InMemorySessionService)
from google.genai import types

import mistakes as m

logging.disable(logging.CRITICAL)
warnings.filterwarnings("ignore")
CASES = [("Loop with no routed exit", m.cycle),
         ("Two branches, no join", m.two_ends),
         ("Route label with no edge", m.no_edge),
         ("run_node, no rerun_on_resume", m.no_rerun),
         ("Placeholder for a missing key", m.missing_key),
         ("Date in state, saved to a database", m.bad_state)]


def sessions(build):
    if build is not m.bad_state:
        return InMemorySessionService()
    if os.path.exists("mistakes.db"):
        os.remove("mistakes.db")
    return DatabaseSessionService(
        db_url="sqlite+aiosqlite:///mistakes.db")


async def run(build):
    svc = sessions(build)
    r = Runner(agent=build(), app_name="demo",  # may fail
               session_service=svc)
    s = await svc.create_session(app_name="demo", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text="hi")])
    last = ""
    async for e in r.run_async(user_id="u", session_id=s.id,
                               new_message=msg):
        if e.error_message:
            raise RuntimeError(e.error_message)
        last = e.node_info.path if e.node_info else last
    s = await svc.get_session(app_name="demo", user_id="u",
                              session_id=s.id)
    kept = {k: type(v).__name__ for k, v in s.state.items()}
    return f"NO ERROR. Last step: {last}. State types: {kept}"


def show(text):
    text = " ".join(str(text).split()).split(" [type=")[0]
    text = text[:230]
    print(textwrap.fill(text, 84, initial_indent="   ",
                        subsequent_indent="   "))


async def main():
    for n, (title, build) in enumerate(CASES, 1):
        print(f"{n}. {title}")
        try:
            show(await run(build))
        except Exception as err:   # demo only: show the error
            show(f"{type(err).__name__}: {err}")


asyncio.run(main())
