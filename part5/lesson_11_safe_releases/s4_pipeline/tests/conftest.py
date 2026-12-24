"""Tests run in a folder of their own, with their own data."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import robot  # noqa: E402, F401  the wall: no call to Gemini


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("STAYDESK_DB", "try.db")
