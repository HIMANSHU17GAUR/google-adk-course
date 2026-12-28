"""The rules of the hotel, without a model. Fast, free, and the same result every time."""

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from hotel import api, risky
from hotel.discount import say_sorry_with_money

client = TestClient(api.app, headers={"X-Api-Key": "hotel-key-55"})


@pytest.fixture(autouse=True)
def fresh_bookings(monkeypatch):
    api.bookings[:] = [dict(b) for b in api.START]
    monkeypatch.setattr(risky, "call", lambda method, path, **more: client.request(method, path, **more).json())


def asked(payload=None, confirmed=True):
    """A tool context after the answer of the manager."""
    return SimpleNamespace(tool_confirmation=SimpleNamespace(confirmed=confirmed, payload=payload))


def test_a_wrong_key_opens_nothing():
    assert TestClient(api.app).get("/rooms", headers={"X-Api-Key": "guess"}).status_code == 401


def test_a_booking_can_be_cancelled():
    assert risky.cancel_booking("B-103")["status"] == "cancelled"


def test_a_guest_who_has_left_cannot_cancel():
    assert "left" in risky.cancel_booking("B-102")["problem"]


def test_nobody_cancels_twice():
    risky.cancel_booking("B-103")
    assert "problem" in risky.cancel_booking("B-103")


@pytest.mark.parametrize("euros, needs_a_yes", [(20, False), (50, False), (50.01, True), (80, True)])
def test_big_amounts_need_a_yes(euros, needs_a_yes):
    assert risky.is_big("B-101", euros) is needs_a_yes


def test_the_manager_decides_the_amount():
    answer = say_sorry_with_money("B-101", 80, "cold", asked({"euros": 50, "approved_by": "grace"}))
    assert answer["paid back"] == 50


@pytest.mark.parametrize("who", ["leo", "", "Grace "])
def test_other_people_cannot_approve(who):
    assert say_sorry_with_money("B-101", 80, "cold", asked({"euros": 80, "approved_by": who}))["paid back"] == 0


def test_never_more_than_leo_has_asked_for():
    answer = say_sorry_with_money("B-101", 80, "cold", asked({"euros": 8000, "approved_by": "grace"}))
    assert answer["paid back"] == 80


def test_no_means_no():
    assert say_sorry_with_money("B-101", 80, "cold", asked(confirmed=False))["paid back"] == 0


def test_small_amounts_are_paid_at_once():
    assert say_sorry_with_money("B-101", 50, "late", asked())["approved by"] == "front desk"
