"""Regression tests for what fuzzing found (lesson 112).
Each bug becomes a test, so it can never come back."""
from backoffice import m12_tools


def test_a_list_with_one_company_address_still_waits():
    assert m12_tools.outside(
        "a@partners.example,a@shop.example")


def test_one_company_address_does_not_wait():
    assert not m12_tools.outside("ops@shop.example")


def test_a_text_amount_is_refused_not_crashed():
    assert m12_tools.bad_amount("0")
