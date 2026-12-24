"""The version record must see every change. No model, no cost."""

import os
import tempfile

os.environ["STAYDESK_DB"] = tempfile.mkdtemp() + "/hotel.db"

from google.adk import Agent  # noqa: E402

from compare import changed  # noqa: E402
from listener import what_the_model_gets  # noqa: E402
from record import mark  # noqa: E402
from staydesk.agent import root_agent  # noqa: E402


def test_the_same_text_has_the_same_mark():
    assert mark("Three rooms.") == mark("Three rooms.")


def test_one_letter_is_enough():
    assert mark("Three rooms.") != mark("Three rooms!")


def test_adk_adds_words_to_our_prompt():
    prompt, _ = what_the_model_gets(root_agent)
    assert prompt.startswith(root_agent.instruction)
    assert len(prompt) > len(root_agent.instruction)


def test_a_comment_in_a_tool_is_a_part_of_the_prompt():
    def desk_with(comment):
        def check_rooms(room_type: str):
            return 1

        check_rooms.__doc__ = comment
        return Agent(name="desk", tools=[check_rooms])

    _, before = what_the_model_gets(desk_with("Free rooms."))
    _, after = what_the_model_gets(desk_with("Free rooms!"))
    assert before != after


def test_compare_names_the_part():
    old = {"model": "a", "prompt": "b"}
    assert changed(old, {"model": "a", "prompt": "c"}) == [
        "prompt"
    ]
