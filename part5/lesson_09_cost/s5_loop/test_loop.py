"""The promises of a limit. No real model, no cost."""

import asyncio

import friendly
import loop
import pytest
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from helper import run
from robot import Looper, bill


def test_our_formula_fits_the_two_real_runs():
    assert bill(10)[0] == pytest.approx(15_649, rel=0.01)
    assert bill(41)[0] == pytest.approx(168_348, rel=0.01)


def test_the_default_limit_is_500(monkeypatch):
    monkeypatch.delenv("ADK_MAX_LLM_CALLS", raising=False)
    assert RunConfig().max_llm_calls == 500


def test_the_limit_stops_the_loop():
    calls, end = asyncio.run(loop.run(RunConfig(max_llm_calls=3)))
    assert (calls, end) == (3, "ADK stopped it")


def test_a_helper_agent_starts_at_zero_again():
    assert asyncio.run(run(as_workflow=False))[:2] == (15, 210)
    assert asyncio.run(run(as_workflow=True))[:2] == (1, 14)


def test_the_guest_gets_a_friendly_answer():
    desk = friendly.Agent(
        name="desk", model=Looper(), tools=[loop.read_page]
    )
    runner = InMemoryRunner(agent=desk)
    said = asyncio.run(friendly.ask(runner, "c", "Price?"))
    assert said == friendly.SORRY
