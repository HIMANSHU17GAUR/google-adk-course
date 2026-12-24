"""If a new ADK version changes the plugins, we want to know."""

import desk
import google.adk.plugins.bigquery_agent_analytics_plugin as bq
import two_local
from google.genai import types
from rows import kinds_of
from to_bigquery import ASHA, SETTINGS, OnPaper, clean, count


def test_the_table():
    names = [column.name for column in bq._get_events_schema()]
    assert len(names) == 17
    assert {"session_id", "trace_id", "user_id"} <= set(names)


def test_by_default_nothing_is_hidden():
    assert bq.BigQueryLoggerConfig().content_formatter is None


def test_the_rows_of_two_questions():
    price = kinds_of("What does a garden-double cost?")
    assert price["LLM_REQUEST"] == price["LLM_RESPONSE"] == 2
    assert price["TOOL_COMPLETED"] == 1
    dog = kinds_of("Can I bring my dog to Seaview?")
    assert dog["LLM_REQUEST"] == 3  # one more: the reader


def test_both_local_plugins_write_the_words():
    text, mode = two_local.file()
    assert (
        two_local.WORD in text
        and two_local.WORD in two_local.screen()
    )
    assert mode == "600"


def test_our_filter():
    """It does not reach every column, and we know which."""
    desk.model.speed = 20
    plugin = OnPaper(SETTINGS)
    found = count("guest-7f3a", plugin)
    assert found.pop("error_message") == 4  # a known hole
    assert not any(found.values())
    assert "formatter_failed" not in plugin.get_drop_stats()


def test_the_user_id_is_never_cleaned():
    found = count(ASHA, OnPaper(SETTINGS))
    assert found["user_id"] and found["attributes"]


def test_a_strange_web_address_does_not_break_the_filter():
    text = "https://hotel.example/?to=asha%40example.com%22"
    found = clean({"text": text, "nights": 2, "more": [None]})
    assert found["nights"] == 2 and found["more"] == [None]
    assert "[mail]" in found["text"]
    content = clean(types.UserContent(text))
    assert type(content) is types.Content
    assert ASHA not in content.parts[0].text
