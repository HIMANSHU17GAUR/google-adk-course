"""Tests run in a folder of their own, with their own data."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ |= {
    "STAGE": "test",
    "DESK_PASSWORD": "only-for-our-tests",
    "CHATS_DB": "memory",
    "STAYDESK_DB": tempfile.mkdtemp() + "/first.db",
    "GOOGLE_API_KEY": "not-a-key",
    "GOOGLE_GEMINI_BASE_URL": "http://127.0.0.1:9",  # nobody
}


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("STAYDESK_DB", "try.db")
