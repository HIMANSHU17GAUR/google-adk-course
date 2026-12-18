"""The real graph, with fake reader and fraud steps."""
import asyncio

import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types

from refund_system.agent import Case, Request, build


def fakes(order_id, amount, level="low"):
    def reader(node_input: str):       # no model call
        return Request(order_id=order_id, amount=amount,
                       reason="broken")

    def fraud(node_input: Case):       # no model call
        return {"level": level, "why": "test"}
    return build(reader=reader, fraud=fraud)


def run(workflow, user="asha") -> str:
    async def go():
        r = InMemoryRunner(agent=workflow, app_name="t")
        s = await r.session_service.create_session(
            app_name="t", user_id=user)
        msg = types.Content(role="user",
                            parts=[types.Part(text="hi")])
        last = ""
        async for e in r.run_async(user_id=user,
                                   session_id=s.id,
                                   new_message=msg):
            for c in e.get_function_calls():
                last = f"PAUSED: {c.args['message']}"
            if e.content and e.content.parts[0].text:
                last = e.content.parts[0].text
        return last
    return asyncio.run(go())


@pytest.mark.parametrize("order, amount, level, user, want", [
    ("A-1001", 1200, "low", "asha", "Refunded Rs 1200"),
    ("A-1001", 1200, "high", "asha", "PAUSED"),
    ("A-2002", 42000, "low", "asha", "PAUSED"),
    ("A-1001", 1200, "low", "ravi", "not your order"),
    ("Z-9999", 100, "low", "asha", "no such order"),
    ("A-1001", 9999, "low", "asha", "amount must be")])
def test_every_route(order, amount, level, user, want):
    assert want in run(fakes(order, amount, level), user)


def test_never_pays_twice():
    first = run(fakes("B-3003", 800), user="ravi")
    again = run(fakes("B-3003", 800), user="ravi")
    assert "Refunded Rs 800" in first
    assert "Nothing paid twice" in again
