"""Tests for the library. No model, no internet, no costs: we look with the numbers of a known section."""

import json

import pytest

import library.search as library
from library.build import FILE
from library.split import all_sections

ROWS = json.loads(FILE.read_text())


@pytest.fixture
def ask_like(monkeypatch):
    """Lets a question have exactly the numbers of one section."""
    def use(source: str):
        numbers = next(row["numbers"] for row in ROWS if row["source"] == source)
        monkeypatch.setattr(library, "to_numbers", lambda text: numbers)
    return use


def test_the_library_is_fresh():
    assert [s.source for s in all_sections()] == [row["source"] for row in ROWS]
    assert [s.text for s in all_sections()] == [row["text"] for row in ROWS]


def test_each_section_is_small():
    assert all(len(row["text"].split()) < 120 for row in ROWS)


def test_it_finds_the_right_section(ask_like):
    ask_like("Leave rules 2026, 5. When your child is ill")
    assert library.search("child")[0]["source"] == "Leave rules 2026, 5. When your child is ill"


def test_old_rules_only_for_old_days(ask_like):
    ask_like("Leave rules 2024, 1. Days off each year")
    today = [row["source"] for row in library.search("days", how_many=50, day="2026-12-26")]
    before = [row["source"] for row in library.search("days", how_many=50, day="2025-06-30")]
    assert not any("2024" in source for source in today)
    assert not any("2026" in source for source in before)


def test_staff_never_gets_pages_for_managers(ask_like):
    secret = next(row["source"] for row in ROWS if row["readers"] == "managers")
    ask_like(secret)
    assert secret not in [row["source"] for row in library.search("pay", how_many=50, role="staff")]
    assert secret in [row["source"] for row in library.search("pay", how_many=50, role="manager")]
