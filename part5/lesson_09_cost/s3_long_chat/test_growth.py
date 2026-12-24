"""Is our calculation like the real ADK? A stand-in model
counts the messages that ADK sends."""

import asyncio

import growth
import pytest
from google.adk import Agent
from google.adk.apps import App
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import (
    LlmEventSummarizer,
)
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types


class Counter(BaseLlm):
    model: str = "stand-in"
    sizes: list = []

    async def generate_content_async(self, request, stream=False):
        self.sizes.append(len(request.contents))
        part = types.Part(text="yes")
        words = types.Content(role="model", parts=[part])
        yield LlmResponse(content=words)


def test_the_summaries_come_when_we_say():
    model = Counter()
    shorter = EventsCompactionConfig(
        summarizer=LlmEventSummarizer(llm=Counter()),
        compaction_interval=growth.EVERY,
        overlap_size=growth.AGAIN,
    )
    app = App(
        name="staydesk",
        root_agent=Agent(name="desk", model=model),
        events_compaction_config=shorter,
    )
    asyncio.run(
        InMemoryRunner(app=app).run_debug(["Hi"] * 25, quiet=True)
    )
    for turn, messages in enumerate(model.sizes, start=1):
        summaries, new = divmod(turn - 1, growth.EVERY)
        assert messages == summaries + 2 * new + 1, turn


def test_one_turn_from_our_head():
    # 922 x 1.50 + 332 x 9.00 = 4,371 dollars for a million
    assert growth.price(1) == pytest.approx(0.4371)


def test_a_short_chat_gets_no_cache_hits():
    assert growth.price(9, cache=True) == growth.price(9)
    assert growth.price(20, cache=True) < growth.price(20)


def test_ten_times_longer_is_more_than_ten_times_dearer():
    assert growth.price(50) > 40 * growth.price(5)
