"""How often can a cache help? And how much time is saved?"""

import time

from cache import TimedCache
from questions import clean, questions

SEARCH = 0.05  # we play the slow search by waiting 50 ms
MINUTE = 60


def search(question):
    time.sleep(SEARCH)
    return f"the sections for: {question}"


def evening(limit, key):
    """200 questions, one every 30 seconds on a pretend clock."""
    now = [0]
    cache = TimedCache(limit, clock=lambda: now[0])
    start = time.perf_counter()
    for question in questions():
        now[0] += 30
        cache.get(key(question), lambda: search(question))
    took = time.perf_counter() - start
    return cache.hits / 2, took  # percent of 200


TESTS = [
    ("no cache", 0, str),
    ("the exact text, 1 hour", 60 * MINUTE, str),
    ("the cleaned text, 1 hour", 60 * MINUTE, clean),
    ("the cleaned text, 5 minutes", 5 * MINUTE, clean),
]

if __name__ == "__main__":
    print("200 made-up questions in 100 minutes, search = 50 ms")
    print("the key, the time limit         found   all searches")
    for name, limit, key in TESTS:
        found, took = evening(limit, key)
        print(f"{name:<30}{found:>5.0f} %{took:>12.1f} s")
