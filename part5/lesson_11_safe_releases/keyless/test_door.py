"""Who comes in, and who does not?"""

import pytest
from door import GITHUB, THIEF, door, note, ours

US = "seaview/staydesk"


def test_our_job_comes_in():
    assert door(note(GITHUB, US), ours).startswith("yes")


def test_without_the_rule_a_stranger_comes_in_too():
    assert door(note(GITHUB, "stranger/tools")).startswith("yes")


@pytest.mark.parametrize(
    "paper",
    [
        note(GITHUB, "stranger/tools"),
        note(GITHUB, US, "test"),
        note(THIEF, US),
        note(GITHUB, US, minutes_ago=10),
    ],
)
def test_everybody_else_stays_outside(paper):
    assert door(paper, ours).startswith("NO")
