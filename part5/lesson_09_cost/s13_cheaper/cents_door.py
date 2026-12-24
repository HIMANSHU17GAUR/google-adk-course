"""Door 3 of our gate counted tokens. Now it also counts cents.

python cents_door.py
"""

import tomllib
from pathlib import Path

from prices import cents

FILE = Path(__file__).with_name("measured.toml")
MEASURED = tomllib.loads(FILE.read_text())
TOO_MUCH = 1.3  # like in gate.py: more than 30 percent


def numbers(name):
    """Tokens and US cents for one question."""
    row = MEASURED[name]
    wrote = row["thinking"] + row["answer"]
    price = cents(name.split()[0], row["input"], wrote)
    return {"tokens": row["input"] + wrote, "cents": price}


def compare(old, new):
    """Not much more tokens, and not much more money."""
    base, now = numbers(old), numbers(new)
    print(f"{old} -> {new}")
    for name in base:
        fine = now[name] <= base[name] * TOO_MUCH
        word = "ok" if fine else "STOP"
        show = "{:>9,.0f}" if name == "tokens" else "{:>9.3f}"
        was = show.format(base[name])
        print(f"  door 3, {name:<7}{was}", end="")
        print(f" ->{show.format(now[name])}  {word}")


if __name__ == "__main__":
    print("One question, tokens measured in Part 3")
    compare("gemini-3.5-flash-lite", "gemini-3.8-flash low")
