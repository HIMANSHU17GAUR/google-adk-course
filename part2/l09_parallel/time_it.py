"""Times the blocking and the non-blocking workflow."""
import asyncio
import time

from google.adk.runners import InMemoryRunner
from google.genai import types

from speed.agent import blocking, root_agent as non_blocking


async def run(wf):
    runner = InMemoryRunner(agent=wf, app_name="speed")
    s = await runner.session_service.create_session(
        app_name="speed", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text="go")])
    start = time.perf_counter()
    async for _ in runner.run_async(
            user_id="u", session_id=s.id, new_message=msg):
        pass
    return time.perf_counter() - start


for wf in (blocking, non_blocking):
    secs = asyncio.run(run(wf))
    print(f"{wf.name:13} three 2-second waits: {secs:.1f} s")
