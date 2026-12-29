"""Fast tests for the team. No model, no network."""

from types import SimpleNamespace

import pytest
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.genai import types

from agents.comet.finished import Alarm, front_desk
from scripts import in_code
from scripts.helper import Talk


def tool_names(agent) -> set[str]:
    return {getattr(tool, "name", None) or tool.__name__ for tool in getattr(agent, "tools", [])}


def everybody(agent):
    yield agent
    for sub in agent.sub_agents:
        yield from everybody(sub)


def test_only_billing_can_pay_money_back():
    assert [agent.name for agent in everybody(front_desk) if "pay_back" in tool_names(agent)] == ["billing"]


def test_only_the_front_desk_can_move_a_line():
    assert [agent.name for agent in everybody(front_desk) if "move_line" in tool_names(agent)] == ["front_desk"]


def test_paying_back_needs_a_yes():
    tool = next(t for t in front_desk.find_agent("billing").tools if getattr(t, "name", "") == "pay_back")
    assert tool._require_confirmation is True


def test_everybody_has_a_good_description():
    for agent in front_desk.sub_agents:
        assert len(agent.description) > 40, agent.name


class Echo(BaseAgent):
    """Only says its own name."""

    async def _run_async_impl(self, ctx):
        yield Event(author=self.name, invocation_id=ctx.invocation_id, content=types.ModelContent(self.name))


@pytest.mark.parametrize("choice, sure, who", [("billing", 0.9, "billing"), ("technical", 0.4, "router"), ("person", 0.9, "router")])
async def test_the_router_hands_over(monkeypatch, choice, sure, who):
    class FakeClassifier:
        def __init__(self, model): ...

        async def classify(self, **_):
            return SimpleNamespace(answers={"department": SimpleNamespace(choice=choice, probabilities={choice: sure})})

    monkeypatch.setattr(in_code, "LlmClassifier", FakeClassifier)
    router = in_code.Router(name="router", sub_agents=[Echo(name="billing"), Echo(name="technical")])
    assert (await Talk(router).say("hello")).who == who


@pytest.mark.parametrize("text, alarm", [("There is smoke!", True), ("it smells burnt", True), ("do I need a firewall?", False)])
async def test_the_alarm_needs_no_model(text, alarm):
    result = await Talk(Echo(name="desk"), plugins=[Alarm("alarm")]).say(text)
    assert ("112" in result.text) is alarm
