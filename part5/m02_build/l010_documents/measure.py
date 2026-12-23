"""Does the search find the right section? First place only."""

import sqlite3

from staydesk.library import (
    FILE,
    build,
    by_meaning,
    by_words,
    together,
)

QUESTIONS = [
    ("Is breakfast included?", "seaview/breakfast"),
    ("Can I bring my dog?", "seaview/pets"),
    ("Can I bring my dog?", "garden/pets"),
    ("Where can I leave my car?", "garden/parking"),
    ("I come with a Tesla. Can I plug it in?", "seaview/parking"),
    (
        "What time do we have to be out?",
        "seaview/arrival-and-departure",
    ),
    (
        "My plans may change. Do I get my money back?",
        "garden/cancellation",
    ),
    ("My mother cannot climb stairs.", "seaview/wheelchair-access"),
    ("We have a baby.", "seaview/children"),
    ("Is there WiFi?", "garden/internet"),
    ("We land at 9. Can somebody pick us up?", "garden/airport"),
    (
        "Our train arrives at midnight. Can we still get in?",
        "garden/quiet-hours",
    ),
]

if __name__ == "__main__":
    print(build(), "sections\n")
    db = sqlite3.connect(FILE)
    total = [0, 0, 0]
    print(f"{'question':<48}{'words':>7}{'meaning':>9}{'both':>6}")
    for question, right in QUESTIONS:
        hotel = right.split("/")[0]
        words = by_words(db, question, hotel)
        meaning = by_meaning(db, question, hotel)
        ways = [words, meaning, together(words, meaning)]
        hits = [keys[:1] == [right] for keys in ways]
        total = [t + h for t, h in zip(total, hits)]
        marks = ["yes" if h else "-" for h in hits]
        print(
            f"{question[:46]:<48}{marks[0]:>7}{marks[1]:>9}"
            f"{marks[2]:>6}"
        )
    print(
        f"{'found, of ' + str(len(QUESTIONS)):<48}"
        f"{total[0]:>7}{total[1]:>9}{total[2]:>6}"
    )
