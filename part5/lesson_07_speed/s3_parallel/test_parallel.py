"""What ADK 2.17.1 really does with two calls in one turn."""

import asyncio

import pytest
import slow_tools as t
from two_tools import THREADS, desk, seconds

WAIT = 0.4


def run(rooms, pets, config=None):
    """Seconds for the two tools; the robot does not wait."""
    agent = desk(rooms, pets, together=True)
    agent.model.turns = [(0, 0, w) for *_, w in agent.model.turns]
    return asyncio.run(seconds(agent, config))


@pytest.fixture(autouse=True)
def short_waits(monkeypatch):
    run(t.rooms_async, t.pets_async)  # warm up
    monkeypatch.setattr(t, "WAIT", WAIT)


def test_async_tools_run_at_the_same_time():
    assert run(t.rooms_async, t.pets_async) < 2 * WAIT


def test_normal_functions_run_one_after_another():
    assert run(t.rooms_sync, t.pets_sync) >= 2 * WAIT


def test_threads_help_normal_functions():
    assert run(t.rooms_sync, t.pets_sync, THREADS) < 2 * WAIT


def test_threads_do_not_help_blocking_async_tools():
    assert run(t.rooms_wrong, t.pets_wrong, THREADS) >= 2 * WAIT


def test_one_error_stops_the_other_tool():
    stopped = []

    async def broken(night: str) -> dict:
        raise ConnectionError("partner is away")

    async def patient(hotel: str) -> dict:
        try:
            await asyncio.sleep(WAIT)
        except asyncio.CancelledError:
            stopped.append(hotel)
            raise

    with pytest.raises(ConnectionError):
        run(broken, patient)
    assert stopped == ["seaview"]
