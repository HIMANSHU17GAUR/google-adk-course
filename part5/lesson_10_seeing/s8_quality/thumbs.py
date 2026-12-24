"""Thumbs are no measure. Generated data, with invented habits.

A happy guest rarely presses a button. An unhappy one does it
more often. And some are unhappy with a correct answer: "no room".
"""

import random

from chats import chats

PRESSES = {"happy": 0.02, "unhappy": 0.25}


def votes(dice):
    """(the chat, "up" or "down") for each guest who presses"""
    for chat in chats():
        bad = chat["truth"] is not None
        unhappy = bad or dice.random() < 0.01
        mood = "unhappy" if unhappy else "happy"
        if dice.random() < PRESSES[mood]:
            yield bad, "down" if unhappy else "up"


if __name__ == "__main__":
    bad = [chat["truth"] is not None for chat in chats()]
    pressed = list(votes(random.Random(5)))
    down = [is_bad for is_bad, vote in pressed if vote == "down"]
    every, votes_all = len(bad), len(pressed)
    rows = (
        ("bad answers", sum(bad), every),
        ("thumbs", votes_all, every),
        ("thumbs down", len(down), votes_all),
        ("  for a bad answer", sum(down), len(down)),
        ("bad, but no thumb", sum(bad) - sum(down), sum(bad)),
    )
    print("generated data")
    for name, some, of in rows:
        print(f"{name:<20}{some:>4} of {of:>5,}{some / of:>6.0%}")
