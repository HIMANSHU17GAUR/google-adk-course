"""Searches the library. It only looks at sections that are valid, and that this person may read."""

import json
from datetime import date

from library.build import FILE, to_numbers


def similar(a: list[float], b: list[float]) -> float:
    """1.0 is the same direction, 0.0 has nothing to do with it."""
    length = lambda x: sum(n * n for n in x) ** 0.5
    return sum(x * y for x, y in zip(a, b)) / (length(a) * length(b))


def search(question: str, how_many: int = 3, day: str | None = None, role: str = "staff") -> list[dict]:
    day = day or date.today().isoformat()
    numbers = to_numbers(f"task: question answering | query: {question}")
    found = []
    for row in json.loads(FILE.read_text()):
        if not row["valid_from"] <= day <= row["valid_to"]:
            continue
        if row["readers"] == "managers" and role != "manager":
            continue
        found.append({"source": row["source"], "text": row["text"],
                      "score": round(similar(numbers, row["numbers"]), 3)})
    return sorted(found, key=lambda row: -row["score"])[:how_many]
