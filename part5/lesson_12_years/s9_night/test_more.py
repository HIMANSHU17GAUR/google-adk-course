"""The calculation, the cards, and the switch."""

import subprocess
import sys

from practice import cards
from what_if import IDEAS, share


def test_only_the_first_row_really_happened():
    assert list(IDEAS.values()) == [59, 53, 35, 29, 0]
    assert round(share(59), 2) == 0.59


def test_every_card_has_an_answer_with_a_level():
    for _, answer in cards():
        assert answer.startswith("Level ")


def test_after_the_switch_nobody_asks_the_model():
    job = [sys.executable, "wrong_words.py"]
    seen = subprocess.run(job, capture_output=True, text=True)
    assert "model calls since the switch: 0" in seen.stdout
    assert "wrong words: 3 of 6" in seen.stdout
