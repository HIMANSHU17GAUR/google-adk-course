"""One change alone leaves one clear trace. No model, no cost."""

from one_sentence import SENTENCE
from which_one import NEW_PAGES, PAGES, different, record


def test_the_document_moves_only_one_number():
    old, new = record("", PAGES), record("", NEW_PAGES)
    seen = {chat: different(old[chat], new[chat]) for chat in old}
    assert seen.pop("breakfast") == "numbers"
    assert set(seen.values()) == {"same"}


def test_together_the_traces_are_mixed():
    old, new = record("", PAGES), record(SENTENCE, NEW_PAGES)
    assert different(old["breakfast"], new["breakfast"]) == (
        "numbers + words"
    )
