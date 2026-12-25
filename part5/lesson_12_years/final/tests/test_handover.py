"""The promises of the handover. No model, no cost."""

import asyncio

import pytest
from desk import talk
from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types
from staydesk.handover import before_the_model, close
from staydesk.handover import hand_over, open_ticket, promise
from staydesk.hotel_db import connect, create


class Robot(BaseLlm):
    """Plays the model: calls hand_over when it reads 'refund'."""

    model: str = "robot"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        part = types.Part(text="the model answers")
        if "refund" in (last.text or ""):
            call = types.FunctionCall(
                name="hand_over",
                args={"reason": "money", "wish": "a refund"},
            )
            part = types.Part(function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


desk = Agent(
    name="desk",
    model=Robot(),
    tools=[hand_over],
    before_agent_callback=before_the_model,
)


def play(*lines):
    log = asyncio.run(talk(desk, lines))
    with connect("try.db") as db:
        tickets = db.execute("SELECT * FROM tickets").fetchall()
    return [t for who, t in log if who == "model"], tickets


@pytest.fixture(autouse=True)
def fresh_hotel():
    create("try.db").close()


def test_the_person_gets_the_real_words():
    _, tickets = play("I am Asha", "I want a refund")
    assert "user: I am Asha" in tickets[0]["chat"]


def test_staydesk_is_quiet_while_a_person_helps():
    said, _ = play("a refund, please", "hello?")
    assert said[-1] == "Our front desk can see your message."


def test_one_chat_has_one_open_ticket():
    _, tickets = play("refund", "refund now!", "refund!!")
    assert len(tickets) == 1
    assert "refund!!" in tickets[0]["chat"]  # the last words


def test_staydesk_talks_again_after_the_person():
    async def done(service, chat, note):
        close(open_ticket(chat.id)["id"])

    said, _ = play("a refund, please", done, "thank you")
    assert said[-1] == "the model answers"


def test_danger_never_waits_for_the_model():
    said, tickets = play("There is a fire in the kitchen")
    assert said == [m for m in said if "112" in m]
    assert tickets[0]["reason"] == "danger"


@pytest.mark.parametrize(
    "line", ["Do you have a fireplace?", "Can I smoke outside?"]
)
def test_no_false_alarm(line):
    assert play(line)[0] == ["the model answers"]


@pytest.mark.parametrize(
    "hour, words",
    [(7, "at 8"), (8, "15 min"), (21, "15 min"), (22, "at 8")],
)
def test_we_promise_only_what_is_true(hour, words):
    assert words in promise(hour)
