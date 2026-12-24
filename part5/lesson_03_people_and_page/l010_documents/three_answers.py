"""Three answers for the last step. No model, no cloud."""

import re
from types import SimpleNamespace

from open_library import open_library
from staydesk.answering import check_source

ctx = SimpleNamespace(state={"keys": [
    "garden/breakfast", "garden/arrival-and-departure",
    "garden/parking"]})
CASES = [
    ("a good answer", "garden/breakfast",
     "Breakfast costs Rs 450 for each person."),
    ("an invented source", "garden/gym",
     "Yes, our gym is open all day."),
    ("a wrong number", "garden/breakfast",
     "Breakfast costs Rs 350 for each person."),
]


def numbers_ok(answer, section):
    """Every number in the answer must be in the section."""
    found = set(re.findall(r"\d+", section))
    return set(re.findall(r"\d+", answer)) <= found


db = open_library()
print(f"{'':<20}{'check_source':<14}numbers")
for name, source, answer in CASES:
    out = check_source(
        {"found": True, "answer": answer, "source": source}, ctx)
    row = db.execute(
        "SELECT text FROM pieces WHERE key = ?", (source,)).fetchone()
    print(f"{name:<20}{'ok' if out['answer'] else 'stopped':<14}"
          f"{'ok' if row and numbers_ok(answer, row[0]) else 'stopped'}")
