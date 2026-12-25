"""One card for a quiet afternoon. Answer aloud, then look.

python practice.py          a card that nobody has chosen
python practice.py 3        card 3
python practice.py 3 look   card 3, and one good answer
"""

import random
import sys
from pathlib import Path


def cards(file="cards.txt"):
    """Pairs: what you hear, and one good answer."""
    text = Path(file).read_text().strip()
    return [card.split("\n> ") for card in text.split("\n\n")]


def main(words):
    deck = cards()
    lucky = random.randint(1, len(deck))
    number = int(words[0]) if words else lucky
    heard, answer = deck[number - 1]
    print(f"card {number} of {len(deck)} (invented)")
    print(heard)
    if "look" in words:
        print("One good answer:", answer)
    else:
        print("Which level? Who does what? What do you do first?")


if __name__ == "__main__":
    main(sys.argv[1:])
