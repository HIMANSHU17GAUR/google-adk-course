"""One chat with four model calls. And if it were only two?

python fewer_calls.py
"""

import tomllib
from pathlib import Path

from prices import cents

MODEL = "gemini-3.5-flash"
FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
SARA = next(c for c in CHATS if c["guest"] == "sara")["calls"]


def together(calls):
    """All tools in the first call, then the answer.

    We assume: the model thinks in its first call as long as
    before, and the last call reads the same as before.
    """
    *tools, last = calls
    asks = sum(said for *_, said in tools)
    first = ["all tools", tools[0][1], tools[0][2], asks]
    return [first, last]


def main():
    print("A double room, and is parking free?  gemini-3.5-flash")
    print("                 calls   input   output   US cents")
    for name, calls in (
        ("as recorded", SARA),
        ("tools together", together(SARA)),
    ):
        read = sum(call[1] for call in calls)
        wrote = sum(call[2] + call[3] for call in calls)
        price = cents(MODEL, read, wrote)
        print(f"{name:<16}{len(calls):>6}{read:>8,}", end="")
        print(f"{wrote:>9,}{price:>11.2f}")
    print("second line: calculated, not recorded")


if __name__ == "__main__":
    main()
