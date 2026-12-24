"""A guest pays once and gets one letter. No model, no cost."""

import pytest

import pay
from bank import charges, open_bank
from crash import STORIES, story


@pytest.mark.parametrize(
    "way, taken", [("careless", 2), ("safe", 1)]
)
def test_the_bank_takes(way, taken, monkeypatch):
    monkeypatch.setattr(pay, "way", way)
    monkeypatch.setattr(pay, "address", open_bank([1, 0]))
    first = pay.pay("SD-1001", 13000)
    second = pay.pay("SD-1001", 13000)
    assert "error" in first and "receipt" in second
    assert len(charges) == taken


def test_another_booking_is_another_payment(monkeypatch):
    monkeypatch.setattr(pay, "way", "safe")
    monkeypatch.setattr(pay, "address", open_bank([]))
    pay.pay("SD-1001", 13000)
    pay.pay("SD-1002", 4200)
    assert charges == [13000, 4200]


@pytest.mark.parametrize(
    "name", [n for n in STORIES if "no " not in n]
)
def test_no_crash_can_lose_a_letter(name):
    letters, numbers = story(*STORIES[name])
    assert letters >= 1 and numbers == 1
