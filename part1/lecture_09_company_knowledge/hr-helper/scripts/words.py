"""Two ways to search: the same words, or the same meaning. Which one finds the right section?"""

import re

from library.search import search
from library.split import all_sections
from scripts.questions import QUESTIONS


def words(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z]+", text.lower()) if len(word) > 3}


def search_words(question: str) -> list[str]:
    """Counts how many words of the question are in each section."""
    rows = [row for row in all_sections() if row.valid_to > "2026-12-31" and row.readers == "everybody"]
    rows.sort(key=lambda row: -len(words(question) & words(row.source + " " + row.text)))
    return [row.source for row in rows]


def search_meaning(question: str) -> list[str]:
    return [row["source"] for row in search(question, how_many=3)]


if __name__ == "__main__":
    right = {"words": 0, "meaning": 0}
    print("words   meaning")
    for question, section in QUESTIONS:
        by_words = search_words(question)[0].startswith(section)
        by_meaning = search_meaning(question)[0].startswith(section)
        right["words"] += by_words
        right["meaning"] += by_meaning
        print(f"{'yes' if by_words else ' - ':7} {'yes' if by_meaning else ' - ':7} {question}")
    print(f"\nright in the first place, of {len(QUESTIONS)}: {right}")
