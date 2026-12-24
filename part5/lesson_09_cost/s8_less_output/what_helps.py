"""Shorter answers, shorter rules, or less thinking?

python what_helps.py
"""

import tomllib
from pathlib import Path

from prices import cents

MODEL = "gemini-3.5-flash"
FILE = Path(__file__).with_name("measured.toml")
MEASURED = tomllib.loads(FILE.read_text())


def thousand(row):
    """US dollars for 1,000 questions."""
    wrote = row["thinking"] + row["answer"]
    return cents(MODEL, row["input"], wrote) * 10


def main():
    now = MEASURED[MODEL]
    changes = {
        "nothing": now,
        "half of the answer": now | {"answer": now["answer"] / 2},
        "half of the input": now | {"input": now["input"] / 2},
        'thinking "low", measured': MEASURED[MODEL + " low"],
    }
    print("1,000 questions, tokens from Part 3, calculated")
    print("what we change              dollars   saved")
    for name, row in changes.items():
        price = thousand(row)
        saved = 1 - price / thousand(now)
        print(f"{name:<25}{price:>10.2f}{saved:>8.0%}")


if __name__ == "__main__":
    main()
