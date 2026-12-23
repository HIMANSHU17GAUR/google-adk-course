"""The promises of the chat page. No model, no cost."""

import json
import os
from pathlib import Path

os.environ["STAYDESK_DB"] = "try.db"
os.environ["CHATS_DB"] = "try_chats.db"

import app as server  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.genai import types  # noqa: E402
from staydesk.hotel_db import connect, create  # noqa: E402


def words(text, partial=False):
    part = types.Part(text=text)
    content = types.Content(role="model", parts=[part])
    return LlmResponse(content=content, partial=partial)


def calls(tool, **args):
    call = types.FunctionCall(name=tool, args=args)
    part = types.Part(function_call=call)
    return LlmResponse(
        content=types.Content(role="model", parts=[part])
    )


WISH = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
    "name": "Asha",
    "email": "asha@example.com",
}


class Robot(BaseLlm):
    """Plays the model with three simple rules."""

    model: str = "robot"

    async def generate_content_async(self, request, stream=False):
        said = request.contents[-1].parts[-1].text or ""
        if "book" in said:
            yield calls("booking", **WISH)
        elif "person" in said:
            yield calls("hand_over", reason="money", wish="help")
        elif "crash" in said:
            raise RuntimeError("secret detail")
        else:
            yield words("Good ", partial=True)
            yield words("morning", partial=True)
            yield words("Good morning")


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    create("try.db").close()
    monkeypatch.setattr(server.root_agent, "model", Robot())


@pytest.fixture
def guest():
    browser = TestClient(server.app)
    browser.get("/")
    return browser


def say(browser, text, answer_to=None):
    body = {"text": text, "answer_to": answer_to}
    lines = browser.post("/say", json=body).text.split("\n\n")
    return [json.loads(line[6:]) for line in lines if line]


def test_the_words_arrive_one_by_one(guest):
    assert say(guest, "hi") == [
        {"add": "Good "},
        {"add": "morning"},
        {"text": "Good morning"},
    ]


def test_the_yes_button_books(guest):
    ask = say(guest, "book it")[-1]
    assert "Rs 8,400" in ask["ask"]
    say(guest, "Yes", ask["id"])
    with connect("try.db") as db:
        assert db.execute("SELECT 1 FROM bookings").fetchone()


def test_a_reload_shows_the_same_chat(guest):
    say(guest, "hi")
    assert guest.get("/history").json() == [
        {"who": "you", "text": "hi"},
        {"text": "Good morning"},
    ]


def test_nobody_sees_the_chat_of_another_guest(guest):
    say(guest, "my secret wish")
    other = TestClient(server.app)
    other.get("/")
    assert other.get("/history").json() == []


def test_a_mistake_stays_on_the_server(guest):
    assert say(guest, "crash") == [{"text": server.SORRY}]


def test_meera_answers_in_the_same_chat(guest):
    say(guest, "a person please")
    ticket = guest.get("/tickets").json()[-1]
    reply = {"text": "Hello, Meera here", "close": True}
    guest.post(f"/tickets/{ticket['id']}", json=reply)
    assert guest.get("/history").json()[-1] == {
        "who": "Meera",
        "text": "Hello, Meera here",
    }


def test_the_page_never_reads_text_as_html():
    assert "innerHTML" not in Path("guest.js").read_text()
