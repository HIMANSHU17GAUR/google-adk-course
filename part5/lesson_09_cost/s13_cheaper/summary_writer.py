"""What do we do with the old questions of a long chat?

python summary_writer.py
"""

from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import (
    LlmEventSummarizer,
)
from google.adk.models import Gemini
from growth import AGAIN, EVERY, FIRST, KEEP, ORDER, SECOND
from growth import SUMMARY, WORDS, WROTE, price
from prices import cents

FLASH = "gemini-3.5-flash"
LITE = "gemini-3.5-flash-lite"

# This model writes the summaries, and only them.
writer = LlmEventSummarizer(llm=Gemini(model=LITE))
shorter = EventsCompactionConfig(
    summarizer=writer,
    compaction_interval=EVERY,  # after 10 new questions
    overlap_size=AGAIN,  # and it reads 2 older ones again
)
# app = App(..., events_compaction_config=shorter)

# Flash also thinks: our assumption, see growth.py. Flash-Lite
# did not think at all in the measurements of Part 3.
THINKS = {FLASH: 130, LITE: 0}


def summary(model, turns=EVERY):
    """US cents for one summary of so many questions."""
    read = ORDER + turns * WORDS
    return cents(model, read, SUMMARY + THINKS[model])


def summaries(turns, model):
    """The chat with Flash, and this model writes summaries."""
    total = price(turns, short=True)
    for number in range(1, turns // EVERY + 1):
        reads = min(number * EVERY, EVERY + AGAIN)
        total += summary(model, reads) - summary(FLASH, reads)
    return total


def last(turns, keep):
    """The filter: the new question and the ones before it."""
    total = 0
    for turn in range(1, turns + 1):
        old = min(turn, keep) - 1
        for new, wrote in zip((FIRST, SECOND), WROTE):
            total += cents(FLASH, new + old * KEEP, wrote)
    return total


def main():
    print("US cents for one chat with gemini-3.5-flash, calculated")
    print(f"{'questions in the chat':<27}{10:>7}{20:>8}{50:>8}")
    for name, way in (
        ("send everything", price),
        ("summaries, by Flash", lambda n: summaries(n, FLASH)),
        ("summaries, by Flash-Lite", lambda n: summaries(n, LITE)),
        ("only the last ten", lambda n: last(n, 10)),
        ("only the last five", lambda n: last(n, 5)),
    ):
        row = "".join(f"{way(n):>8.1f}" for n in (10, 20, 50))
        print(f"{name:<26}{row}")
    print("one summary of ten questions:", end=" ")
    print(f"Flash {summary(FLASH):.2f}, Lite {summary(LITE):.2f}")


if __name__ == "__main__":
    main()
