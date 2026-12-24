"""We check the calculator with a bill made by hand."""

import tomllib
from pathlib import Path

import pytest
from month import CHAT, GROUPS, bill
from prices import cents

FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
SMALL = GROUPS["2 hotels"]


def test_the_small_group_by_hand():
    parts, chats = bill(SMALL)
    assert chats == 2 * 20 * 30
    assert parts["model"] == pytest.approx(1_200 * 0.0073)
    # 0.0413 + 3.75 x 0.007 + 10 x 0.000232877, for 730 hours
    assert parts["database"] == pytest.approx(51.01, abs=0.01)
    # one copy that waits: 730 x 3,600 seconds x 0.000005
    assert parts["Cloud Run"] == pytest.approx(13.14 + 0.16, 0.01)


def test_only_the_model_depends_on_the_chat_price():
    cheap, _ = bill(SMALL, chat=CHAT)
    dear, _ = bill(SMALL, chat=CHAT * 10)
    assert dear["model"] == pytest.approx(cheap["model"] * 10)
    assert dear["database"] == cheap["database"]


def test_the_price_of_a_chat_comes_from_the_real_chats():
    total = sum(
        cents("gemini-3.5-flash", read, thought + said)
        for chat in CHATS
        for _, read, thought, said in chat["calls"]
    )
    assert CHAT == pytest.approx(total / len(CHATS), abs=0.005)
