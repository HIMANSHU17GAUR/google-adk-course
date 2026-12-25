"""Practice for the interview. Say your answer aloud first.

python ask_me.py       one question from questions.txt
python ask_me.py 5     five questions, none of them twice
"""

import random
import sys
import time
from pathlib import Path

FILE = Path(__file__).with_name("questions.txt")
ALL = [
    line.split(" | ")
    for line in FILE.read_text(encoding="utf-8").splitlines()
    if " | " in line
]


def ask(question, answer):
    start = time.perf_counter()
    input(f"{question}\n  your answer, aloud. Then press Enter: ")
    print(f"  you needed {time.perf_counter() - start:.0f} seconds")
    print(f"  mine: {answer}")
    return input("  Was yours as good? y or n: ") == "y"


if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    good = sum(ask(*pair) for pair in random.sample(ALL, many))
    print(f"{good} of {many}")
