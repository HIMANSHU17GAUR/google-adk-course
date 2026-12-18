"""Unit tests: the rules, with no model and no runner."""
from refund_flow.agent import Refund, policy


def refund(amount):
    return Refund(order_id="A-1", amount=amount, reason="x")


def test_small_refund_is_automatic():
    assert policy(refund(1500)).actions.route == "auto"


def test_limit_itself_is_automatic():
    assert policy(refund(2000)).actions.route == "auto"


def test_big_refund_needs_review():
    assert policy(refund(2001)).actions.route == "review"


def test_zero_is_invalid():
    assert policy(refund(0)).actions.route == "invalid"
