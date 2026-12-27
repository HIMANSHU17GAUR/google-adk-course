"""Tests for the tools. No model, no internet, no costs."""

from types import SimpleNamespace

import pytest
from google.adk.tools import FunctionTool

from agents.order_helper import tools
from shop.database import connect, fill

ANA = SimpleNamespace(state={"user:customer_id": "C1"})
BEN = SimpleNamespace(state={"user:customer_id": "C2"})


@pytest.fixture(autouse=True)
def fresh_shop():
    fill()


def test_ana_sees_her_order():
    assert tools.get_order("a-1042", ANA)["status"] == "delivered"


def test_ana_does_not_see_the_order_of_ben():
    assert "problem" in tools.get_order("A-1043", ANA)


def test_too_late_for_a_return():
    assert "45 days" in tools.start_return("A-1045", "too small", ANA)["problem"]


def test_a_return_twice_is_still_one_return():
    tools.start_return("A-1042", "too small", ANA)
    tools.start_return("A-1042", "too small", ANA)
    with connect(read_only=True) as db:
        assert db.execute("SELECT count(*) FROM returns").fetchone()[0] == 1


def test_no_new_address_when_the_parcel_is_on_the_way():
    assert "problem" in tools.change_address("A-1043", "9 Oak Street", "York", BEN)


def test_the_model_cannot_see_the_customer_number():
    inputs = FunctionTool(tools.get_order)._get_declaration().parameters_json_schema["properties"]
    assert list(inputs) == ["order_id"]
