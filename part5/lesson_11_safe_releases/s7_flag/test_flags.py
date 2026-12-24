"""What a switch must promise. No server, no model."""

import flags
import pytest


@pytest.fixture(autouse=True)
def own_table(tmp_path, monkeypatch):
    monkeypatch.setattr(flags, "FILE", tmp_path / "flags.db")


def test_an_unknown_switch_is_off():
    assert not flags.is_on("a_new_idea", "asha")


def test_on_and_off():
    flags.turn("late_departure", 100)
    assert flags.is_on("late_departure", "asha")
    flags.turn("late_departure", 0)
    assert not flags.is_on("late_departure", "asha")


def test_a_guest_does_not_jump():
    flags.turn("late_departure", 30)
    first = flags.is_on("late_departure", "asha")
    for _ in range(20):
        assert flags.is_on("late_departure", "asha") == first
