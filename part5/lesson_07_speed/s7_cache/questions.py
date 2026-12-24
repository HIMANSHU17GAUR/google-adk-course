"""200 made-up questions of guests, about eight things."""

import random
import re

TOPICS = [  # the first ones come more often
    ["When is breakfast?", "Breakfast times?", "Free breakfast?"],
    ["Can I bring my dog?", "Are dogs allowed?", "Pets ok?"],
    ["Is parking free?", "Is there parking?", "Any parking?"],
    ["When is check-in?", "What time can I arrive?"],
    ["Is there a pool?", "When does the pool open?"],
    ["Can I cancel?", "What if I cancel?"],
    ["Is there wifi?", "Do you have internet?"],
    ["Is there a lift?", "Wheelchair access?"],
]
OFTEN = [30, 20, 15, 10, 10, 6, 5, 4]


def questions(count=200):
    pick = random.Random(7)
    for _ in range(count):
        [topic] = pick.choices(TOPICS, OFTEN)
        text = pick.choice(topic)
        change = pick.choice([str, str, str.lower, str.upper])
        yield change(text) + pick.choice(["", "", " ", "!"])


def clean(text):
    """Small letters, no marks, no extra spaces."""
    return " ".join(re.findall(r"\w+", text.lower()))
