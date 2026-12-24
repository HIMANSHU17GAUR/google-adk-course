"""Can we trust our clock? We know the waiting times here."""

import asyncio
from types import SimpleNamespace

import pytest
from desk import ASKED, app, front_desk, reader
from google.adk.models import LlmResponse
from google.genai import types
from one_answer import ask
from timing import Timing


@pytest.fixture
def steps(monkeypatch):
    quick = [(0.10, 0, t[2]) for t in front_desk.model.turns]
    monkeypatch.setattr(front_desk.model, "turns", quick)
    monkeypatch.setattr(reader.model, "turns", [(0.2, 0, "ok")])
    timing = Timing()
    asyncio.run(ask(app(timing), ASKED))
    return timing


def test_every_step_is_there(steps):
    names = [name.split()[1] for name, *_ in steps.steps]
    assert names == [
        "front_desk",
        "answering",
        "reader",
        "front_desk",
    ]


def test_the_reader_waits_two_tenths(steps):
    _, start, end = steps.steps[2]
    assert end - start == pytest.approx(0.2, abs=0.05)


def test_the_first_word_comes_before_the_end(steps):
    assert 0.8 < steps.first_word <= steps.total


def test_a_thought_is_not_the_first_word():
    """Gemini may think, and may send an empty last piece."""
    timing = Timing()
    timing.zero, timing.desk = 0, "front_desk"
    who = SimpleNamespace(agent_name="front_desk")
    thought = types.Part(text="A dog. I must look.", thought=True)

    def hear(content):
        piece = LlmResponse(content=content, partial=True)
        asyncio.run(
            timing.after_model_callback(
                callback_context=who, llm_response=piece
            )
        )

    hear(types.Content(parts=[thought]))
    hear(None)
    assert timing.first_word is None
    hear(types.Content(parts=[types.Part(text="Yes")]))
    assert timing.first_word
