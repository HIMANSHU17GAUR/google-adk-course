"""Looks at 5 of 100 chats, and then at all of them.

python sample.py          the numbers
python sample.py show     the chats that we found in the sample
"""

import hashlib
import sys
from collections import Counter

from chats import chats
from rules import RULES, problems


def chosen(chat, percent=5):
    """The number of the chat decides, not the dice.

    So every process chooses the same chats, also tomorrow.
    """
    code = hashlib.sha256(chat["chat"].encode()).hexdigest()
    return int(code[:8], 16) % 100 < percent


def count(some):
    """How many chats break each rule?"""
    return Counter(
        name for chat in some for name in problems(chat)
    )


if __name__ == "__main__":
    every = list(chats())
    some = [chat for chat in every if chosen(chat)]
    print("generated data;", len(some), "of", len(every), "chats")
    if "show" in sys.argv:
        for chat in some:
            for name in problems(chat):
                words = chat["answer"].strip() or "(nothing)"
                print(f"{chat['chat']}  {name:<16}{words}")
        raise SystemExit
    print("rule broken        sample  so maybe   all")
    small, full = count(some), count(every)
    for name in RULES:
        maybe = round(small[name] * len(every) / len(some))
        found = f"{small[name]:>7}{maybe:>10}{full[name]:>6}"
        print(f"{name:<18}{found}")
