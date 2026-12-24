"""The promises of a good retry. No model, no waiting."""

import asyncio

import pytest
from google.adk.models import FallbackModel
from google.adk.models.llm_request import LlmRequest
from google.genai import errors
from retry import PLANS, TRIES
from small_model import SmallModel


async def talk(model):
    return [
        r
        async for r in model.generate_content_async(LlmRequest())
    ]


def test_a_full_model_says_429():
    with pytest.raises(errors.ClientError) as refused:
        asyncio.run(talk(SmallModel(places=0)))
    assert refused.value.code == 429


def test_waits_grow():
    plan = PLANS["wait 1, 2, 4, 8"]
    waits = [plan(n) for n in range(TRIES - 1)]
    assert waits == sorted(waits)
    assert waits[-1] == 8 * waits[0]


def test_jitter_makes_two_guests_different():
    plan = PLANS["  + a lot of jitter"]
    assert len({plan(0) for _ in range(50)}) == 50


def test_the_second_model_helps():
    second = SmallModel(model="second", seconds=0)
    both = FallbackModel(models=[SmallModel(places=0), second])
    answer = asyncio.run(talk(both))
    assert "free room" in answer[0].content.parts[0].text
    assert second.calls == 1
