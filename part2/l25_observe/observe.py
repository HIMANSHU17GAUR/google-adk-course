"""Runs the loan workflow with the cost plugin attached."""
import asyncio
import sys

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from cost_plugin import CostPlugin

sys.path.insert(0, "../l09_parallel")
from loan_check.agent import root_agent  # noqa: E402

app = App(name="loans", root_agent=root_agent,
          plugins=[CostPlugin()])


async def main(text):
    r = InMemoryRunner(app=app)
    s = await r.session_service.create_session(
        app_name="loans", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for e in r.run_async(
            user_id="u", session_id=s.id, new_message=msg):
        path = e.node_info.path if e.node_info else ""
        if path.endswith("decide@1"):
            print(e.content.parts[0].text)


asyncio.run(main(sys.argv[1]))
