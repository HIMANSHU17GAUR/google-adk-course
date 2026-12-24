"""What reaches the model, and what does not. No model needed."""

import os
import tempfile

os.environ.setdefault(
    "STAYDESK_DB", tempfile.mkdtemp() + "/hotel.db"
)

import one_word  # noqa: E402
from staydesk import tools  # noqa: E402
from forgotten import missing  # noqa: E402


def test_a_new_name_changes_only_the_prompt():
    old, new = one_word.marks(), one_word.marks(name="desk")
    assert new[0] != old[0] and new[1] == old[1]


def test_the_model_does_not_see_the_longest_stay(monkeypatch):
    old = one_word.marks()
    monkeypatch.setattr(tools, "MAX_NIGHTS", 7)
    assert one_word.marks() == old


def test_a_forgotten_part_is_found():
    old = {"commit": "a", "prompt": "b", "documents": "c"}
    new = {"commit": "d", "prompt": "e", "documents": "f"}
    gaps = missing("- prompt: one nice detail", old, new)
    assert gaps == {"prompt": False, "documents": True}
