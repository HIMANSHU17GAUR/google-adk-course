"""The speed budget of StayDesk, as a test in our gate.

Our goal for a price question: the first word after 3 seconds.
The model needs about 2.5 of them, so 0.5 are left. Our part may
take 0.3, and 0.2 stay free for a slow day.
"""

import asyncio
import time

import pytest
from desk import front_desk
from google.adk.runners import InMemoryRunner
from percentiles import average, percentile

BUDGET = 0.3
ANSWERS = 100


async def one_answer(chat):
    runner = InMemoryRunner(agent=front_desk)
    start = time.perf_counter()
    await runner.run_debug("Free?", session_id=chat, quiet=True)
    return time.perf_counter() - start


@pytest.fixture(scope="module")
def times():
    async def measure():
        await one_answer("warm up")  # not counted
        return [await one_answer(f"{n}") for n in range(ANSWERS)]

    found = asyncio.run(measure())
    print(f"\nstand-in model, {ANSWERS} answers,", end=" ")
    print(f"our part: average {average(found):.2f} s, ", end="")
    print(f"p95 {percentile(found, 95):.2f} s")
    return found


def test_the_average_is_in_the_budget(times):
    assert average(times) <= BUDGET


def test_95_of_100_guests_are_in_the_budget(times):
    p95 = round(percentile(times, 95), 2)
    assert p95 <= BUDGET, f"p95 is {p95} s, allowed: {BUDGET} s"
