"""Unit tests for the store tools: no model, no network."""
import pytest

from support import store


class FakeContext:
    """Stands in for ToolContext: only .state is needed."""

    def __init__(self):
        self.state = {}


def test_get_order_found():
    order = store.get_order("A-1001")
    assert order["item"] == "electric kettle"
    assert order["amount"] == 1500


def test_get_order_cleans_the_id():
    order = store.get_order("  a-1001 ")
    assert order["order_id"] == "A-1001"


def test_unknown_order_is_an_error_not_a_crash():
    assert "error" in store.get_order("Z-9999")


@pytest.mark.parametrize("amount, refunded", [
    (1, True), (1500, True), (1501, False)])
def test_refund_up_to_the_order_total(amount, refunded):
    ctx = FakeContext()
    result = store.refund("A-1001", amount, "broken", ctx)
    assert ("refunded" in result) == refunded


@pytest.mark.parametrize("amount, refunded", [
    (2000, True), (2001, False)])
def test_refund_limit_boundary(amount, refunded):
    ctx = FakeContext()
    result = store.refund("D-5005", amount, "faulty", ctx)
    assert ("refunded" in result) == refunded


def test_no_refund_before_delivery():
    ctx = FakeContext()
    result = store.refund("A-2002", 500, "late", ctx)
    assert "error" in result


def test_the_same_order_is_not_refunded_twice():
    ctx = FakeContext()
    first = store.refund("B-3003", 850, "faulty", ctx)
    second = store.refund("B-3003", 850, "faulty", ctx)
    assert first["receipt"] == "R-B-3003"
    assert "already refunded" in second["error"]
    assert ctx.state["refunded"] == ["B-3003"]


@pytest.mark.parametrize("topic, expected", [
    ("return policy", "returns"), ("Refunds", "refunds"),
    ("warranty claim", "warranty")])
def test_help_article_finds_the_topic(topic, expected):
    assert store.help_article(topic)["topic"] == expected


def test_help_article_unknown_topic_lists_topics():
    assert "returns" in store.help_article("parking")["error"]
