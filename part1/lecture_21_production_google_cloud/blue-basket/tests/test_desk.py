"""The server without a model and without Google Cloud."""

import os
import tempfile

os.environ |= {
    "MODEL": "practice",
    "LOGIN": "test",
    "GOOGLE_CLOUD_PROJECT": "my-adk-project",
    "GOOGLE_CLOUD_LOCATION": "global",
    "DATABASE": f"sqlite+aiosqlite:///{tempfile.mkdtemp()}/chats.db",
    "CALLS": "6",
    "SECONDS_EACH": "0",
}

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from server import settings  # noqa: E402
from server.app import app  # noqa: E402


@pytest.fixture(scope="module")
def web():
    with TestClient(app) as client:
        yield client


def ask(web, text, person, chat="c1"):
    return web.post("/ask", json={"text": text, "chat": chat}, headers={"x-test-user": person})


def test_health(web):
    assert web.get("/health").json() == {"ok": True}


def test_only_finance_sees_invoices(web):
    assert "1290" in ask(web, "Is invoice R-78 correct?", "grace@bluebasket.example").json()["answer"]
    assert "Only the finance team" in ask(web, "Is invoice R-78 correct?", "omar@bluebasket.example").json()["answer"]


def test_the_chat_of_somebody_else_stays_closed(web):
    ask(web, "Where is order A-1001?", "ann@bluebasket.example", "same-name")
    assert ask(web, "Where is order A-1001?", "bo@bluebasket.example", "same-name").json()["new_chat"]


def test_the_daily_limit(web):
    answers = [ask(web, "Where is order A-1001?", "cleo@bluebasket.example").json()["answer"] for _ in range(3)]
    assert "coffee grinder" in answers[1] and "enough for today" in answers[2]


def test_a_very_long_question_stays_outside(web):
    assert ask(web, "x" * 2001, "omar@bluebasket.example").status_code == 422


def test_without_a_login_nothing_works(web, monkeypatch):
    monkeypatch.setenv("LOGIN", "iap")
    monkeypatch.setenv("IAP_AUDIENCE", "nobody")
    assert ask(web, "Where is order A-1001?", "omar@bluebasket.example").status_code == 401


def test_the_practice_login_never_works_on_cloud_run(monkeypatch):
    monkeypatch.setenv("K_SERVICE", "company-desk")
    with pytest.raises(SystemExit):
        settings.read()
