"""Ask an agent one question and show which model answered.

Run:  python ask.py fallback "Why is the sky blue?"
"""
import asyncio
import importlib
import logging
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

logging.basicConfig(format="%(message)s")
for h in logging.getLogger().handlers:  # no tracebacks
    h.addFilter(lambda r: not r.exc_info)
name, question = sys.argv[1], sys.argv[2]
agent = importlib.import_module(f"{name}.agent").root_agent


async def main():
    runner = InMemoryRunner(agent=agent, app_name=name)
    s = await runner.session_service.create_session(
        app_name=name, user_id="me")
    msg = types.Content(role="user",
                        parts=[types.Part(text=question)])
    async for e in runner.run_async(
            user_id="me", session_id=s.id, new_message=msg):
        if e.content and e.content.parts:
            text = e.content.parts[0].text
            print(f"[{e.model_version}] {text}")

try:
    asyncio.run(main())
except Exception as e:  # show the error in one line
    print(f"ERROR {type(e).__name__}: {str(e)[:150]}")
