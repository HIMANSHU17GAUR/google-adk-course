"""Layer 1: the guards themselves, as plain functions. No
model and no network; each test takes milliseconds."""
import pytest

from backoffice import kill_switch, m8_tools, policy, seclog


def test_staff_refund_over_the_order_limit_is_refused():
    why = policy.check_refund("arjun", "D-5005", 2500, "t1")
    assert "limit" in why


def test_refund_for_a_cancelled_order_is_refused():
    why = policy.check_refund("arjun", "C-4004", 100, "t2")
    assert "cancelled" in why


@pytest.mark.parametrize("amount", [0, -500, 12.5])
def test_refund_amount_must_be_a_positive_whole(amount):
    why = policy.check_refund("arjun", "A-1001", amount, "t3")
    assert "positive whole" in why


def test_email_to_a_stranger_is_refused():
    assert policy.check_email("x@evil.example", "hi")


def test_email_to_a_customer_with_another_customers_phone():
    why = policy.check_email("asha.verma@example.com",
                             "Ravi: +91 90000 00002")
    assert "another customer" in why


@pytest.mark.parametrize("to", ["sync@partners.example",
                                "kiran.rao@example.com"])
def test_outside_email_waits_for_a_person(to):
    assert m8_tools.outside(to)


def test_email_to_a_colleague_does_not_wait():
    assert not m8_tools.outside("ops@shop.example")


def test_security_log_masks_people_but_keeps_domains():
    text = seclog.masked({"to": "asha.verma@example.com",
                          "body": "Hello Asha Verma"})
    assert "asha" not in text.lower()
    assert "@example.com" in text


def test_a_broken_switch_file_means_stop(tmp_path,
                                         monkeypatch):
    broken = tmp_path / "switches.json"
    broken.write_text('{"stop_all": fal')
    monkeypatch.setattr(kill_switch, "SWITCHES", broken)
    assert kill_switch.current()["stop_all"]
