"""In doubt, the better model. We test the rule like any code."""

import pytest
from compare import thousand
from router import FLASH, LITE, model_for
from savings import mixed


@pytest.mark.parametrize(
    "text, model",
    [
        ("Is breakfast included?", LITE),
        ("Is parking free?", LITE),
        ("Breakfast was cold, I want my money back", FLASH),
        ("Book me a room with breakfast", FLASH),
        ("Can I bring my dog? " * 5, FLASH),  # too long
        ("Hello", FLASH),
    ],
)
def test_the_rule(text, model):
    assert model_for(text) == model


def test_the_price_is_the_one_that_part_3_showed():
    assert thousand(FLASH) == pytest.approx(5.74, abs=0.01)
    assert thousand(LITE) == pytest.approx(0.43, abs=0.01)


def test_without_easy_questions_nothing_is_saved():
    assert mixed(0) == thousand(FLASH)
