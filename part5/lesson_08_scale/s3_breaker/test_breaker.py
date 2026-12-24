"""The promises of the breaker. We move the clock ourselves."""

import asyncio

import pytest
from breaker import Breaker, sorry
from google.adk.models import LlmResponse


class Story:
    """A breaker, and a clock that waits for us."""

    def __init__(self):
        self.now = 100.0
        self.breaker = Breaker(
            limit=3, pause=2, clock=lambda: self.now
        )

    def may_ask(self):
        answer = self.breaker.before_model_callback()
        return asyncio.run(answer) is None

    def error(self, times=1):
        for _ in range(times):
            asyncio.run(self.breaker.on_model_error_callback())

    def answer(self, response):
        asyncio.run(
            self.breaker.after_model_callback(
                llm_response=response
            )
        )


@pytest.fixture
def story():
    return Story()


def test_two_errors_are_not_enough(story):
    story.error(2)
    assert story.may_ask()


def test_three_errors_stop_all_calls(story):
    story.error(3)
    assert not story.may_ask()


def test_after_the_pause_one_guest_tries(story):
    story.error(3)
    story.now += 2
    assert [story.may_ask() for _ in range(3)] == [
        True,
        False,
        False,
    ]


def test_a_real_answer_opens_the_way(story):
    story.error(3)
    story.answer(LlmResponse())
    assert story.may_ask()


def test_our_own_sorry_is_not_a_real_answer(story):
    story.error(3)
    story.answer(sorry())  # ADK sends this one, too
    assert not story.may_ask()
