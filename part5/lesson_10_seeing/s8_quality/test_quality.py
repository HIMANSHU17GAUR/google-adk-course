"""The rules, the choice of the sample, the thumbs, the judge."""

import random

import pytest
from chats import chats
from judge import judged
from rules import problems
from sample import chosen
from thumbs import votes


@pytest.mark.parametrize(
    "question, answer, wanted",
    [
        ("How much?", "2 nights cost Rs 8,400.", []),
        (
            "How much?",
            "2 nights cost Rs 7,900.",
            ["price is known"],
        ),
        ("How much?", "", ["not empty"]),
        ("How much?", "कुल Rs 8,400।", ["same language"]),
        ("दाम क्या है?", "It costs Rs 8,400.", ["same language"]),
        ("दाम क्या है?", "कुल Rs 8,400।", []),
        ("How much?", "Sorry, I cannot look now.", []),
        # What the rules do not see:
        ("How much?", "It costs 7900 rupees.", []),
        ("Kitna hai?", "It costs Rs 8,400.", []),  # Hindi, too
        ("How much?", "Rs 8,400. Dogs are welcome.", []),
    ],
)
def test_the_rules(question, answer, wanted):
    tool = {"free": 2, "total_rs": 8400}
    chat = {"question": question, "answer": answer, "tool": tool}
    assert problems(chat) == wanted


def test_about_five_percent_and_always_the_same():
    every = list(chats(20_000))
    some = [chat for chat in every if chosen(chat)]
    assert 0.045 < len(some) / len(every) < 0.055
    assert some == [chat for chat in every if chosen(chat)]


def test_a_bigger_sample_has_the_small_one_in_it():
    for chat in chats():
        if chosen(chat, 5):
            assert chosen(chat, 20)


def test_most_findings_are_false_when_mistakes_are_rare():
    found, real = judged(0.01, 0.90, 0.05)
    assert (found, real) == (585, 90)


def test_the_thumbs_look_much_worse_than_the_answers():
    thumbs = [thumb for _, thumb in votes(random.Random(5))]
    assert thumbs.count("down") / len(thumbs) > 0.4
