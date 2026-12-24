"""One more sentence in the prompt. What is different?

python one_sentence.py
"""

import asyncio
import hashlib
import json
import os
import re

os.environ["STAYDESK_DB"] = "try.db"

from desk import talk  # noqa: E402
from listener import what_the_model_gets  # noqa: E402
from offline import offline_desk  # noqa: E402
from staydesk.hotel_db import create  # noqa: E402

SENTENCE = (
    "\nAdd one nice detail about the hotel to every answer."
)
CHATS = {
    "a price": ["What does a double cost?"],
    "a booking": ["Please book it.", "yes"],
    "breakfast": ["When is breakfast at Seaview?"],
    "a gym": ["Is there a gym?"],
    "paid twice": ["You took the money twice!"],
}


def mark(text):
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def behaviour(agent):
    """For each chat: the tools, the numbers, and the words."""
    record = {}
    create("try.db").close()
    for name, lines in CHATS.items():
        log = asyncio.run(talk(agent, lines))
        said = " ".join(
            text for who, text in log if who == "model"
        )
        record[name] = {
            "tools": [
                text for who, text in log if who == "calls"
            ],
            "numbers": re.findall(r"\d[\d,:]*", said),
            "words": re.findall(r"[a-z]+", said.lower()),
        }
    return record


def show(name, old, new):
    print(f"mark of the {name:<12}{mark(old)} -> {mark(new)}")


def main():
    agents = offline_desk(), offline_desk(SENTENCE)
    old, new = (behaviour(agent) for agent in agents)
    print("One more sentence in the prompt, stand-in model")
    show("prompt", *(what_the_model_gets(a)[0] for a in agents))
    show("behaviour", json.dumps(old), json.dumps(new))
    print("chat        tools     numbers   words   new words")
    for name in CHATS:
        a, b = old[name], new[name]
        tools, numbers = (
            "same" if a[part] == b[part] else "CHANGED"
            for part in ("tools", "numbers")
        )
        extra = [w for w in b["words"] if w not in a["words"]]
        count = f"{len(a['words'])}->{len(b['words'])}"
        print(
            f"{name:<12}{tools:<10}{numbers:<10}{count:<8}",
            end="",
        )
        print(" ".join(extra))


if __name__ == "__main__":
    main()
