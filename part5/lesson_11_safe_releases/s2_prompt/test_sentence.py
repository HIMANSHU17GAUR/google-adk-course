"""What the behaviour record must notice. No model, no cost."""

from offline import offline_desk
from one_sentence import CHATS, SENTENCE, behaviour


def test_the_same_agent_gives_the_same_record():
    assert behaviour(offline_desk()) == behaviour(offline_desk())


def test_the_new_sentence_changes_only_the_words():
    old = behaviour(offline_desk())
    new = behaviour(offline_desk(SENTENCE))
    for name in CHATS:
        assert old[name]["tools"] == new[name]["tools"]
        assert old[name]["numbers"] == new[name]["numbers"]
        assert old[name]["words"] != new[name]["words"]


def test_no_document_knows_the_courtyard():
    from staydesk.library import sections

    assert not any("courtyard" in text for *_, text in sections())
