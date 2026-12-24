"""Two changes. First each one alone, and then both together.

python which_one.py
"""

import offline
from one_sentence import CHATS, SENTENCE, behaviour

PAGES = list(offline.sections())
NEW_PAGES = [
    (key, hotel, text.replace("7:00 to 10:30", "7:30 to 10:30"))
    for key, hotel, text in PAGES
]
CHANGES = {  # name: the new rules, and the pages of the hotel
    "the sentence": (SENTENCE, PAGES),
    "the document": ("", NEW_PAGES),
    "both together": (SENTENCE, NEW_PAGES),
}


def record(rules, pages):
    offline.sections = lambda: pages
    return behaviour(offline.offline_desk(rules))


def different(old, new):
    """Which parts of one chat are not the same?"""
    parts = [part for part in old if old[part] != new[part]]
    return " + ".join(parts) or "same"


def show(first, cells):
    row = "".join(f"{cell:<15}" for cell in cells)
    print(f"{first:<13}{row}".rstrip())


def main():
    old = record("", PAGES)
    new = [record(*change) for change in CHANGES.values()]
    print("stand-in model; what is not as before?")
    show("chat", CHANGES)
    for chat in CHATS:
        row = [different(old[chat], one[chat]) for one in new]
        show(chat, row)


if __name__ == "__main__":
    main()
