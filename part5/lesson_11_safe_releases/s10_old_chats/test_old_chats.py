"""Old chats must survive a release. Stand-in model, no cost."""

import asyncio

import pytest
from old_chats import one_case, turn
from waiting import waits_for

import versions as v
from cases import CASES
from contact import BothWish
from google.adk.sessions import InMemorySessionService
from google.genai import types


def play(name):
    return asyncio.run(one_case(*CASES[name]))


@pytest.mark.parametrize("name", CASES)
def test_every_new_version_works_for_a_new_chat(name):
    """Fair play: only the old chats may have a problem."""
    _, new = CASES[name]
    assert asyncio.run(one_case(new, new)) == ["booked", "-"]


def test_the_yes_is_lost_after_a_new_name():
    assert play("the tool has a new name")[0] == "asked again"


def test_every_repair_works():
    repairs = [name for name in CASES if "REPAIR" in name]
    assert len(repairs) == 4
    for name in repairs:
        assert play(name)[0] == "booked"


async def waiting_chat(agent):
    chats = InMemorySessionService()
    names = {"app_name": "staydesk", "user_id": "asha"}
    await chats.create_session(**names, session_id="chat")
    wish = types.UserContent("Please book it.")
    await turn(agent, chats, wish)
    return await chats.get_session(**names, session_id="chat")


def test_we_see_who_waits():
    for agent, tool in (
        (v.desk(v.flow()), "booking"),
        (v.desk(v.confirmed(v.book_room)), "book_room"),
    ):
        chat = asyncio.run(waiting_chat(agent))
        assert waits_for(chat) == tool


def test_a_new_chat_gets_the_new_name():
    _, repaired = CASES["REPAIR: the old name still works"]
    chat = asyncio.run(waiting_chat(repaired))
    assert waits_for(chat) == "reserve"


def test_the_model_sees_only_the_new_word():
    form = BothWish.model_json_schema()["properties"]
    assert "contact" in form and "email" not in form
