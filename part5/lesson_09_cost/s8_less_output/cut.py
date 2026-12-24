"""A low max_output_tokens: what would happen to our 21 calls?

python cut.py
"""

import tomllib
from pathlib import Path

from prices import cents

MODEL = "gemini-3.5-flash"
FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
CALLS = [call for chat in CHATS for call in chat["calls"]]


def cut(limit):
    """Complete, cut in the answer, cut before the first word."""
    complete = in_answer = no_word = price = 0
    for _, read, thought, said in CALLS:
        price += cents(MODEL, read, min(limit, thought + said))
        if thought + said <= limit:
            complete += 1
        elif thought < limit:
            in_answer += 1
        else:
            no_word += 1  # paid, and the guest reads nothing
    return complete, in_answer, no_word, price


def main():
    print(f"{len(CALLS)} real calls, and a limit. Calculated.")
    print("limit   complete  cut answer  no word  US cents")
    for limit in (2_000, 500, 200, 100):
        print("{:>5,}".format(limit), end="")
        print("{:>11}{:>12}{:>9}{:>10.2f}".format(*cut(limit)))


if __name__ == "__main__":
    main()
