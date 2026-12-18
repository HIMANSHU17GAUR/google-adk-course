"""Runs the strict and the safe batch on one list."""
import asyncio
import logging
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

from price_batch.agent import root_agent as safe, strict

logging.basicConfig(format="%(message)s")
for h in logging.getLogger().handlers:
    h.addFilter(lambda r: not r.exc_info)


async def run(wf, text):
    runner = InMemoryRunner(agent=wf, app_name="batch")
    s = await runner.session_service.create_session(
        app_name="batch", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for e in runner.run_async(
            user_id="u", session_id=s.id, new_message=msg):
        if e.content and e.content.parts:
            print(f"  {e.content.parts[0].text}")


items = sys.argv[1]
for wf in (strict, safe):
    print(f"{wf.name}: {items}")
    try:
        asyncio.run(run(wf, items))
    except Exception as e:
        print(f"  FAILED {type(e).__name__}: {e}")
