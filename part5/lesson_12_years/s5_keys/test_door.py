import json

import door
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def own_file(tmp_path, monkeypatch):
    monkeypatch.setattr(door, "FILE", tmp_path / "keys.json")


def status(key):
    names = {"X-Key": key, "X-Page": "test"}
    return TestClient(door.app).get("/rooms", headers=names)


def test_both_keys_open_the_door():
    door.save_keys(old="first", new="second")
    assert status("first").status_code == 200
    assert status("second").status_code == 200


def test_the_old_key_is_dead_after_we_remove_it():
    door.save_keys(new="second")
    assert status("first").status_code == 401


def test_the_file_never_has_the_key_itself():
    door.save_keys(new="second")
    assert "second" not in json.dumps(door.FILE.read_text())
