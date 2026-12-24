"""Count the model calls. A count does not change with the day."""

import asyncio
import time

import pytest
from desk import desk
from google.adk.apps import App
from google.adk.plugins import BasePlugin
from google.adk.runners import InMemoryRunner


class Count(BasePlugin):
    """Writes down who calls the model."""

    calls = []

    async def before_model_callback(
        self, *, callback_context, llm_request
    ):
        self.calls.append(callback_context.agent_name)


async def ask(plugin):
    app = App(name="desk", root_agent=desk, plugins=[plugin])
    runner = InMemoryRunner(app=app)
    await runner.run_debug("Free?", session_id="warm", quiet=True)
    plugin.calls, start = [], time.perf_counter()
    await runner.run_debug("Free?", session_id="chat", quiet=True)
    return plugin.calls, time.perf_counter() - start


@pytest.fixture(scope="module")
def answer():
    return asyncio.run(ask(Count("count")))


def test_our_part_needs_less_than_300_ms(answer):
    assert answer[1] <= 0.3


def test_a_price_question_needs_two_model_calls(answer):
    calls = answer[0]
    assert len(calls) <= 2, " + ".join(calls)
