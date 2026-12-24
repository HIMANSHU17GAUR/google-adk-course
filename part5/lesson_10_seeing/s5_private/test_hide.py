"""The filter: what it must hide, and what it must not touch."""

import json
import random

import filter_and_json as demo
import hide
import pytest
from in_the_spans import fail_once, times
from where import WAYS, leaks, write


@pytest.mark.parametrize(
    "text, wanted",
    [
        ("to asha@example.com.", "to [mail]."),
        ("<Asha.R+goa@mail.example.com>", "<[mail]>"),
        ("a@example.com, b@example.org", "[mail], [mail]"),
        ("pay with 4242-4242-4242-4242!", "pay with [card]!"),
        ("4242 4242 4242 4242 12/28", "[card] 12/28"),
        ("5555555555554444", "[card]"),
        ("3782 822463 10005", "[card]"),
        ("q=asha%40example.com", "q=[mail]"),
    ],
)
def test_it_hides(text, wanted):
    assert hide.hide(text) == wanted


@pytest.mark.parametrize(
    "text",
    [
        "seaview-double, 2027-01-08 to 2027-01-10",
        "Rs 13,000 for 2 nights",
        "phone +91 98765 43210",  # is this private? decide!
        "4242 4242 4242 4241",  # one digit is wrong: no card
        "4bf92f3577b34da6a3ce929d0e0e4736",  # a trace id
    ],
)
def test_it_does_not_touch(text):
    assert hide.hide(text) == text


def test_only_the_whole_line_is_safe():
    safe = [
        n for n, way in WAYS.items() if not any(leaks(write(way)))
    ]
    assert safe == ["clean the whole line"]


def test_one_number_of_ten_is_a_false_alarm():
    """The Luhn check is only one digit: 1 of 10 passes it."""
    dice = random.Random(5)
    numbers = [
        str(dice.randrange(4 * 10**15, 5 * 10**15))
        for _ in range(5000)
    ]
    hidden = sum(
        hide.hide(number) == "[card]" for number in numbers
    )
    assert 0.08 < hidden / 5000 < 0.12


@pytest.mark.parametrize(
    "text",
    [
        "asha at example dot com",
        "I am Asha Rao, room 12",
        "in 2027 4242 4242 4242 4242",
        "four two four two, four two four two",
    ],
)
def test_known_holes(text):
    """No pattern finds these. Do not log the guest's words."""
    assert hide.hide(text) == text


def test_the_spans_are_clean_too():
    fail_once()
    assert times("normal")[1] > 0
    assert times("cleaned") == (times("normal")[0], 0)


def test_clean_before_keeps_the_line_whole():
    line = json.loads(demo.clean_before(demo.LINE))
    assert line["message"] == 'GET /find?name="Asha"&mail=[mail]'
    assert line["ms"] == 21


def test_clean_after_breaks_this_line():
    assert demo.is_json(demo.clean_after(demo.LINE)) == "NO"
