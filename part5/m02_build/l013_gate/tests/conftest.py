"""Tests run in a folder of their own, with their own data."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ["STAYDESK_DB"] = "try.db"
os.environ["CHATS_DB"] = tempfile.mkdtemp() + "/chats.db"


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
