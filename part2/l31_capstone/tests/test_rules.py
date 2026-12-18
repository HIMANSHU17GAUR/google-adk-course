"""Unit tests: rules and decisions, no model, no runner."""
import pytest

from refund_system.agent import Case, decide, rules


def case(**changes):
    base = dict(order_id="A-1", amount=500, reason="broken",
                user="asha", item="kettle", owner="asha",
                price=1500)
    return Case(**{**base, **changes})


def test_own_order_in_range_is_ok():
    assert rules(case()) == "ok"


def test_unknown_order():
    assert rules(case(owner="", price=0)) == "no such order"


def test_someone_elses_order():
    assert rules(case(user="ravi")) == "not your order"


@pytest.mark.parametrize("amount", [0, -5, 1501])
def test_amount_out_of_range(amount):
    assert rules(case(amount=amount)).startswith("amount")


@pytest.mark.parametrize("amount, level, route", [
    (2000, "low", "auto"), (2001, "low", "manager"),
    (100, "medium", "manager"), (100, "high", "manager")])
def test_decide(amount, level, route):
    checks = {"rules": "ok", "fraud": {"level": level}}
    event = decide(checks, {"amount": amount})
    assert event.actions.route == route
