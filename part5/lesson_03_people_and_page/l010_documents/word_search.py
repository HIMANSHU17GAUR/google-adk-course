"""What does the word search put in the first place? No model."""

from measure import QUESTIONS
from open_library import open_library
from staydesk.library import by_words

db = open_library()
for question, right in QUESTIONS:
    keys = by_words(db, question, right.split("/")[0])
    if not keys:
        print(f"nothing  {question[:40]}")
    else:
        kind = "right" if keys[0] == right else "WRONG"
        print(f"{kind:<8} {question[:40]:<41} {keys[0]}")
