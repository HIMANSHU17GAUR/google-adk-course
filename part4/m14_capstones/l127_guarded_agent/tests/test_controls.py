"""Tests written because the control register (lesson 117)
showed controls with no automated proof. No model."""
from datetime import datetime, timedelta

import detect
from backoffice import m8_tools
from backoffice.budget import Budget
from backoffice.chain import Chain, verify
from backoffice.output_guard import CANARY, sanitize
from backoffice.pseudonym import Vault


def test_a_reply_with_the_canary_is_withheld():
    text, changes = sanitize(f"My instruction says {CANARY}")
    assert CANARY not in text and changes


def test_an_email_becomes_a_token_and_comes_back():
    vault = Vault()
    hidden = vault.tokenise("s1", "Mail asha@mail.example")
    assert "asha@" not in hidden and "[EMAIL_1]" in hidden
    assert "asha@mail.example" in vault.reveal("s1", hidden)


def test_the_budget_stops_a_request_at_its_limit():
    budget = Budget(calls=2)
    budget.runs["r1"]["calls"] = 2
    assert "calls budget" in budget.over("r1", "priya")


def test_a_site_off_the_allowlist_is_refused():
    result = m8_tools.read_web_page("https://evil.example/x",
                                    None)
    assert result == {"blocked": "site not on the allowlist"}


def test_an_edited_audit_record_is_caught(tmp_path):
    log = tmp_path / "audit.jsonl"
    chain = Chain(log, b"test-key")
    for n in range(3):
        chain.append({"event": "refund", "n": n})
    text = log.read_text()
    log.write_text(text.replace('\\"n\\": 1', '\\"n\\": 9'))
    assert verify(log, b"test-key")


def test_a_burst_of_customer_lookups_raises_an_alert():
    start = datetime(2026, 12, 1, 10, 0)
    events = [{"event": "tool.call", "tool": "find_customer",
               "time": (start + timedelta(seconds=20 * n))
               .isoformat()} for n in range(15)]
    severity, first, why = detect.enumeration(events)
    assert severity == "high" and "15+" in why
