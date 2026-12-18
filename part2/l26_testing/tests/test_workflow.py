"""Workflow tests: the real graph, with a fake AI step."""
import asyncio

import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types

from refund_flow.agent import build


def fake_reader(amount):
    def reader(node_input: str):      # no model call
        return {"order_id": "A-7", "amount": amount,
                "reason": "damaged"}
    return reader


def run(workflow) -> list[str]:
    async def go():
        r = InMemoryRunner(agent=workflow, app_name="t")
        s = await r.session_service.create_session(
            app_name="t", user_id="u")
        msg = types.Content(role="user",
                            parts=[types.Part(text="hi")])
        out = []
        async for e in r.run_async(
                user_id="u", session_id=s.id,
                new_message=msg):
            if e.content and e.content.parts:
                out.append(e.content.parts[0].text)
        return out
    return asyncio.run(go())


@pytest.mark.parametrize("amount, expected", [
    (500, "approved"), (9000, "review"), (-5, "not valid")])
def test_routes(amount, expected):
    messages = run(build(fake_reader(amount)))
    assert expected in messages[-1]
