"""Do the cheaper ways really do what we say? No real model."""

import asyncio

import cents_door
import fewer_calls
import pytest
import strict_router
import summary_writer
from google.adk import Agent
from google.adk.apps import App
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import (
    LlmEventSummarizer,
)
from google.adk.models import BaseLlm, LlmResponse
from google.adk.plugins.context_filter_plugin import (
    ContextFilterPlugin,
)
from google.adk.runners import InMemoryRunner
from google.genai import types
from growth import price
from prices import cents


class Counter(BaseLlm):
    model: str = "chat"
    calls: int = 0
    sizes: list = []

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        self.sizes.append(len(request.contents))
        part = types.Part(text="yes")
        words = types.Content(role="model", parts=[part])
        yield LlmResponse(content=words)


def test_the_summary_comes_from_the_other_model():
    big, small = Counter(), Counter(model="summary")
    app = App(
        name="staydesk",
        root_agent=Agent(name="desk", model=big),
        events_compaction_config=EventsCompactionConfig(
            summarizer=LlmEventSummarizer(llm=small),
            compaction_interval=10,
            overlap_size=2,
        ),
    )
    asyncio.run(
        InMemoryRunner(app=app).run_debug(["Hi"] * 20, quiet=True)
    )
    assert (big.calls, small.calls) == (20, 2)


def test_the_filter_keeps_ten_with_the_new_one():
    model = Counter()
    app = App(
        name="staydesk",
        root_agent=Agent(name="desk", model=model),
        plugins=[ContextFilterPlugin(num_invocations_to_keep=10)],
    )
    asyncio.run(
        InMemoryRunner(app=app).run_debug(["Hi"] * 15, quiet=True)
    )
    # nine old questions with their answers, and the new one
    assert model.sizes[-1] == 2 * 9 + 1
    everything = summary_writer.last(10, 10)
    assert everything == pytest.approx(price(10))


def test_our_config_names_the_small_model():
    writer = summary_writer.shorter.summarizer
    assert writer._llm.model == "gemini-3.5-flash-lite"


def test_with_flash_it_is_the_table_of_growth():
    for turns in (9, 10, 20, 50):
        ours = summary_writer.summaries(turns, summary_writer.FLASH)
        assert ours == pytest.approx(price(turns, short=True))


def test_two_calls_read_half():
    first, last = fewer_calls.together(fewer_calls.SARA)
    assert first[1] + last[1] == 1_152
    assert sum(c[1] for c in fewer_calls.SARA) == 2_335


def test_a_fooled_small_model_cannot_book():
    ask = strict_router.ask
    loose = strict_router.choose_model
    strict = strict_router.choose_model_and_tools
    assert asyncio.run(ask(loose)) == ("hotel_rules, book_room", 1)
    assert asyncio.run(ask(strict)) == ("hotel_rules", 0)


def test_tokens_are_not_cents():
    small = cents_door.numbers("gemini-3.5-flash-lite")
    big = cents_door.numbers("gemini-3.8-flash low")
    assert big["tokens"] < small["tokens"] * 1.3
    assert big["cents"] > small["cents"] * 6


def test_a_handbook_in_an_explicit_cache():
    # 10,000 tokens. Storage: 1 dollar, 1 million tokens, 1 hour
    fresh = cents("gemini-3.5-flash", 10_000, 0)
    hit = cents("gemini-3.5-flash", 10_000, 0, cached=10_000)
    storage = 10_000 / 1_000_000 * 100
    assert (fresh, hit, storage) == (1.5, pytest.approx(0.15), 1)
    # one hour: one call is dearer, two calls are cheaper
    assert fresh + storage + 1 * hit > 1 * fresh
    assert fresh + storage + 2 * hit < 2 * fresh
