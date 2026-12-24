"""If a new ADK version changes the rules, we want to know."""

import one_request
import pytest
from google.adk.cli.cli_tools_click import main
from guest_words import SETTINGS, search
from keep import one_answer

EXPECTED = [  # in spans, in logs
    (False, False),
    (False, True),
    (False, True),
    (True, False),
    (True, True),
    (True, False),
    (False, False),
]


@pytest.mark.parametrize(
    "setting, wanted", list(zip(SETTINGS, EXPECTED))
)
def test_where_the_words_go(setting, wanted):
    assert search(setting[1]) == wanted


def test_the_four_kinds_of_spans():
    spans, _ = one_answer("What does a garden-double cost?")
    names = {span.name.split()[0] for span in spans}
    assert names == {
        "invoke_workflow",
        "invoke_agent",
        "generate_content",
        "execute_tool",
        "database",  # this one is ours
    }


def test_nothing_goes_to_the_cloud_by_itself():
    """We ask the installed adk command, not a blog post."""
    deploy = main.commands["deploy"].commands
    for command in (
        main.commands["web"],
        main.commands["api_server"],
        deploy["cloud_run"],
        deploy["gke"],
        deploy["agent_engine"],
    ):
        options = {o.name: o.default for o in command.params}
        assert not options["otel_to_cloud"]
        assert not options["trace_to_cloud"]


def test_only_this_request_is_recorded():
    ours = one_request.search(one_request.record())
    assert ours == ["YES", "YES"]
    assert one_request.search() == ["no", "no"]


def test_the_lock_is_stronger(monkeypatch):
    monkeypatch.setenv(one_request.LOCK, "true")
    ours = one_request.search(one_request.record())
    assert ours == ["no", "no"]
