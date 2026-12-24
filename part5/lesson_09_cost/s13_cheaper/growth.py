"""What does a chat cost when it gets longer? Calculated.

python growth.py
"""

from prices import cents

MODEL = "gemini-3.5-flash"
# One real turn: the model asks for a tool, then it answers.
FIRST = 357  # input of call 1: rules, tools, a short question
SECOND = 565  # input of call 2: the same, plus the tool result
WROTE = 160, 172  # output of the two calls, with the thinking
KEEP = 390  # so much longer is the history after each turn
# Our compaction: a summary after every 10 turns. Its writer
# reads only the words: of the 390 tokens, 244 are thinking.
EVERY, AGAIN, SUMMARY = 10, 2, 300
WORDS, ORDER = 390 - 244, 170  # ORDER: "please summarize ..."
CACHE_MIN = 4_096  # a shorter beginning is never cached


def history(turn, short):
    """How many old tokens does this turn send again?"""
    if not short:
        return (turn - 1) * KEEP
    summaries, new_turns = divmod(turn - 1, EVERY)
    return summaries * SUMMARY + new_turns * KEEP


def price(turns, short=False, cache=False):
    """US cents for the whole chat.

    short: with summaries. cache: every possible cache hit.
    """
    total = before = 0
    for turn in range(1, turns + 1):
        for new, wrote in zip((FIRST, SECOND), WROTE):
            read = new + history(turn, short)
            # The same beginning as one call ago? Not after a
            # summary: then the beginning is a new text.
            same = before if read > before else 0
            cached = same if cache and same >= CACHE_MIN else 0
            total += cents(MODEL, read, wrote, cached)
            before = read
        if short and turn % EVERY == 0:  # write a summary
            read = ORDER + min(turn, EVERY + AGAIN) * WORDS
            total += cents(MODEL, read, SUMMARY + 130)
    return total


def main():
    print("US cents for one chat, gemini-3.5-flash, calculated")
    print("turns  send all  per turn  summaries  cache  both")
    for turns in (1, 5, 10, 20, 50):
        everything = price(turns)
        print(
            f"{turns:>5}{everything:10.1f}"
            f"{everything / turns:10.2f}"
            f"{price(turns, short=True):11.1f}"
            f"{price(turns, cache=True):7.1f}"
            f"{price(turns, short=True, cache=True):6.1f}"
        )


if __name__ == "__main__":
    main()
