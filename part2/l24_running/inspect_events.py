"""Prints every event of one run, field by field."""
import asyncio
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

sys.path.insert(0, "../l09_parallel")
from loan_check.agent import root_agent  # noqa: E402

ASK = "Asha Rao, salary 1.5 lakh a month, loan of 40 lakh"


def describe(e):
    path = e.node_info.path if e.node_info else ""
    print(path)
    if e.output is not None:
        print(f"    output: {str(e.output)[:52]}")
    if e.actions and e.actions.route:
        print(f"    route:  {e.actions.route}")
    if e.actions and e.actions.state_delta:
        print(f"    state:  {list(e.actions.state_delta)}")
    parts = e.content.parts if e.content else None
    if parts and parts[0].text:
        text = " ".join(parts[0].text.split())
        print(f"    text:   {text[:52]}")


async def main():
    r = InMemoryRunner(agent=root_agent, app_name="loans")
    s = await r.session_service.create_session(
        app_name="loans", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    async for e in r.run_async(
            user_id="u", session_id=s.id, new_message=msg):
        describe(e)


asyncio.run(main())
