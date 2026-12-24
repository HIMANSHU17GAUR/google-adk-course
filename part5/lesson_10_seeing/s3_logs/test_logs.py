"""Are our log lines complete, safe, and easy to search?"""

import asyncio
import io
import json

import as_json
import ask
import desk
import one_line
import pytest
from logbook import Logbook
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

trace.set_tracer_provider(TracerProvider())
desk.model.speed = 20
MUST = {"severity", "time", "message", "chat", "guest", "ms"}


def lines_of(question):
    paper = io.StringIO()
    as_json.start(paper)
    asyncio.run(desk.ask(question, Logbook()))
    return [json.loads(x) for x in paper.getvalue().splitlines()]


def test_every_line_has_the_facts():
    for line in lines_of("What does a room cost?"):
        assert MUST <= line.keys()
        assert line["logging.googleapis.com/trace"]


def test_one_answer_is_one_trace():
    lines = lines_of("Can I bring my dog?")
    key = "logging.googleapis.com/trace"
    assert len(lines) == 2
    assert len({line[key] for line in lines}) == 1


def test_the_words_of_the_guest_are_not_there():
    lines = lines_of("I am Asha Rao, asha@example.com. A room?")
    assert "Rao" not in str(lines)
    assert "asha" not in str(lines).lower()


def test_one_guest_has_one_nickname():
    name = as_json.nickname
    one, two = name("asha@example.com"), name("Asha@Example.com")
    assert one == two != name("ravi@example.com")


@pytest.mark.parametrize(
    "test, yes",
    [
        ("ms>100", True),
        ("ms<100", False),
        ("tool=check_rooms", True),
        ("tool!=check_rooms", False),
        ("chat=abc", False),  # no such fact in this line
        ("minute>=23:10", True),
    ],
)
def test_the_small_search(test, yes):
    line = {"tool": "check_rooms", "ms": 250, "minute": "23:12"}
    assert ask.fits(line, test) == yes


def test_only_our_formatter_makes_fields():
    good = [
        name
        for name, text in one_line.WAYS.items()
        if all(map(one_line.has_fields, text.splitlines()))
    ]
    assert good == ["an error, as_json.py"]
