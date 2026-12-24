"""Where do the cents of one chat go? Real token counts.

python one_chat.py
"""

import tomllib
from pathlib import Path

from prices import cents

MODEL = "gemini-3.5-flash"
CALLS = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(CALLS.read_text())["chat"]


def average():
    """Input, thinking and answer tokens of an average chat."""
    calls = [call for chat in CHATS for call in chat["calls"]]
    columns = list(zip(*calls))[1:]
    return [sum(column) / len(CHATS) for column in columns]


def main():
    read, thought, said = average()
    parts = {
        "input": (read, cents(MODEL, read, 0)),
        "thinking": (thought, cents(MODEL, 0, thought)),
        "answer": (said, cents(MODEL, 0, said)),
    }
    tokens = read + thought + said
    price = cents(MODEL, read, thought + said)
    count = len(CHATS)
    print(f"Shop assistant: the average of {count} real chats,")
    print(f"each with one message, {MODEL}")
    print("            tokens   share    US cents   share")
    for name, (count, cost) in parts.items():
        print(
            f"{name:<9}{count:9,.0f}{count / tokens:8.0%}"
            f"{cost:12.3f}{cost / price:8.0%}"
        )
    print(f"{'together':<9}{tokens:9,.0f}{price:20.3f}\n")
    print("The same chat in three price classes, US cents")
    for tier in ("standard", "priority", "batch"):
        price = cents(MODEL, read, thought + said, tier=tier)
        print(f"{tier:<9}{price:8.3f}")


if __name__ == "__main__":
    main()
