"""Shows each attempt with a timestamp."""
import asyncio
import logging
import sys
import time

from google.adk.runners import InMemoryRunner
from google.genai import types

from tracker.agent import root_agent

logging.disable(logging.CRITICAL)   # keep output short


async def main(text):
    runner = InMemoryRunner(agent=root_agent, app_name="t")
    s = await runner.session_service.create_session(
        app_name="t", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    t0 = time.perf_counter()
    try:
        async for e in runner.run_async(
                user_id="u", session_id=s.id,
                new_message=msg):
            at = f"{time.perf_counter() - t0:4.1f}s"
            if e.error_code:
                print(f"{at}  ERROR {e.error_code}: "
                      f"{e.error_message}")
            elif e.content and e.content.parts:
                print(f"{at}  {e.content.parts[0].text}")
    except Exception as err:
        print(f"FAILED: {type(err).__name__}: {err}")


asyncio.run(main(sys.argv[1]))
