"""The answer is wrong. Which half has the problem: the search, or the model? First look at the search."""

from library.search import search
from scripts.questions import QUESTIONS

places = {}
for question, right in QUESTIONS:
    found = [row["source"] for row in search(question, how_many=10)]
    places[question] = next((n for n, source in enumerate(found, 1) if source.startswith(right)), 99)

for limit in (1, 2, 3, 5):
    good = sum(place <= limit for place in places.values())
    print(f"with {limit} section{'s' if limit > 1 else ' '}  the right one is there: {good} of {len(QUESTIONS)}")

print("\nnot in the first place:")
for question, place in places.items():
    if place > 1:
        print(f"  place {place}: {question}")
        for row in search(question, how_many=place):
            print(f"     {row['score']}  {row['source']}")
