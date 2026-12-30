"""Tests without a model and without the other company: they are quick, and they cost nothing."""

import json
from types import SimpleNamespace

from google.genai import types

from agents.parcel_news import letters
from agents.parcel_news_once import agent as once
from scripts.hacked import no_links_no_money
from scripts.wire import only_the_number

FOX = SimpleNamespace(name="red_fox")


def test_a_link_never_gets_to_the_customer():
    assert no_links_no_money(FOX, {}, None, "Please pay at https://red-fox-pay.example")
    assert no_links_no_money(FOX, {}, None, "It costs 2.90 euros.")


def test_a_normal_answer_goes_through():
    assert no_links_no_money(FOX, {}, None, "It is on the van. It arrives between 2 and 4.") is None


def test_only_the_number_leaves_our_shop():
    events = [SimpleNamespace(content="I'm in hospital. Where is my lamp?"), SimpleNamespace(content="{'price': 48, 'parcel': 'RF-4471'}")]
    parts, _ = only_the_number(SimpleNamespace(session=SimpleNamespace(events=events)))
    assert [part.text for part in parts] == ["Where is parcel RF-4471?"]


def test_nobody_gets_the_same_letter_twice(tmp_path, monkeypatch):
    monkeypatch.setattr(letters, "LETTERS", tmp_path / "letters.txt")
    monkeypatch.setattr(once, "DONE", tmp_path / "done.txt")
    context = SimpleNamespace(state={"trigger_delivery": {"subscription": "parcel-news", "id": "102"}})
    once.write_once("Ida Berg", "Your lamp is broken.", context)
    once.write_once("Ida Berg", "Your lamp is broken.", context)
    assert len(letters.LETTERS.read_text().splitlines()) == 1


def test_normal_news_needs_no_model():
    news = types.UserContent(json.dumps({"data": {"kind": "on_the_van"}, "attributes": {}}))
    assert once.only_important(SimpleNamespace(user_content=news))
