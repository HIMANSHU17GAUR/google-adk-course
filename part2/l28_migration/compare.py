"""Runs the 1.x-style and the 2.x-style pipeline."""
import asyncio
import logging
import warnings

from google.adk.runners import InMemoryRunner
from google.genai import types

logging.disable(logging.WARNING)
warnings.filterwarnings("always", message=".*Workflow")
warnings.formatwarning = lambda m, *a, **k: f"WARNING: {m}\n"

from new_pipeline.agent import root_agent as new  # noqa: E402
from old_pipeline.agent import root_agent as old  # noqa: E402


async def run(agent, text):
    r = InMemoryRunner(agent=agent, app_name="m")
    s = await r.session_service.create_session(
        app_name="m", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for e in r.run_async(
            user_id="u", session_id=s.id, new_message=msg):
        if e.content and e.content.parts[0].text:
            path = e.node_info.path if e.node_info else ""
            print(f"  [{e.author} | path={path or '-'}]")


for agent in (old, new):
    print(agent.name)
    asyncio.run(run(agent, "a steel water bottle"))
