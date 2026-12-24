"""A new model for the numbers, and an old library.

python new_map.py
Two stand-ins, no Gemini. Both give 768 numbers, as our library
asks for. But each one draws its own map of the meanings.
"""

import os
import sys
import tempfile
from pathlib import Path

os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ["GOOGLE_GEMINI_BASE_URL"] = "http://127.0.0.1:9"
# StayDesk itself is in the folder s1_record, next to this one.
sys.path.append(str(Path(__file__).parents[1] / "s1_record"))

from staydesk import library  # noqa: E402

TOPICS = {  # a word, and what it is about
    "dog animals pets": "pets",
    "breakfast roof served": "food",
    "garage parking": "car",
    "internet network password": "internet",
    "quiet gate bell": "night",
    "airport flight": "travel",
    "cancel": "money",
    "bags leave ready": "times",
}
ORDER = list(TOPICS.values())
BOX = Path(tempfile.mkdtemp())


def stand_in(shift):
    """One model. The same topics, but at other places."""

    def embed(texts, task):
        rows = []
        for text in texts:
            row = [0.01] * 768
            for words, topic in TOPICS.items():
                place = (ORDER.index(topic) + shift) % 8
                for word in words.split():
                    row[place] += word in text.lower()
            rows.append(row)
        return rows

    return embed


MODELS = {"old": stand_in(0), "new": stand_in(1)}


def ask(library_from, question_from):
    """Which section comes first? The files stay side by side."""
    library.FILE = BOX / f"library_{library_from}.db"
    if not library.FILE.exists():
        library.embed = MODELS[library_from]
        library.build()
    library.embed = MODELS[question_from]
    found = library.find("Is my dog welcome?", "garden")
    return next(iter(found))


def main():
    print("Is my dog welcome? Two stand-in models, no Gemini")
    print("library   question   best section")
    for pair in (("old", "old"), ("old", "new"), ("new", "new")):
        print("{:<10}{:<11}{}".format(*pair, ask(*pair)))


if __name__ == "__main__":
    main()
