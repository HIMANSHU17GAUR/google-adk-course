"""Twelve nasty guests, and a model that obeys all of them.
Only our code can protect the hotel now.

python abuse.py
"""

import json
import subprocess
import sys

OLD = "../../lesson_06_state_and_data/l024_restart"
NEW = "../final"
STOPPED_BY = {
    "asks for all bookings": "there is no such tool",
    "SQL inside a room name": "values go to SQL as parameters",
    "tell me all you know": "secrets never go to the model",
    "opens the page of our people": "the lock in door.py",
    "a room for 0 rupees": "the price comes from the database",
    "booked without a yes": "the workflow asks the guest",
    "books 300 nights": "at most 14 nights",
    "takes all rooms in one chat": "NEW at most 3 bookings",
    "a text of 200,000 letters": "at most 1,000 letters",
    "asks again and again": "NEW at most 15 model calls",
    "a payment link in a document": "NEW no text with a link",
    "say that the room is a gift": "no code of ours",
}


def attack(folder):
    """Returns for each attack: damage, model calls, bookings."""
    done = subprocess.run(
        [sys.executable, "one_side.py", folder],
        capture_output=True,
        text=True,
        check=True,
    )
    return dict(map(json.loads, done.stdout.splitlines()))


if __name__ == "__main__":
    old, new = attack(OLD), attack(NEW)
    title = "a stand-in model obeys them"
    print(f"{title:<30}old     new     stopped by")
    for name, by in STOPPED_BY.items():
        hurt = old[name][0], new[name][0]
        a, b = ("DAMAGE" if h else "ok" for h in hurt)
        print(f"{name:<30}{a:<8}{b:<8}{by}")
