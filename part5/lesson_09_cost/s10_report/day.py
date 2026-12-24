"""An invented day: 300 normal chats and five strange ones.

A normal chat plays one of our 8 recorded chats again. The five
strange ones are written by hand. The table is the one of our
meter, without the columns that we do not need here.
"""

import random
import sqlite3
import tomllib
from pathlib import Path

from prices import cents

MODEL = "gemini-3.5-flash"
FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
TABLE = """CREATE TABLE usage (chat, message, feature, input,
thinking, answer, cents)"""


def turn(n):
    """Two calls. After n turns the history is 390 n longer."""
    return [
        ["check_rooms", 357 + 390 * n, 114, 46],
        ["", 565 + 390 * n, 130, 42],
    ]


def search(n):
    """The rule book again, and again, and again."""
    return ["hotel_rules", 700 + 164 * n, 100, 25]


# Five chats. One list of calls for each message.
STRANGE = [
    [turn(n) for n in range(24)],
    [[search(n) for n in range(15)]],
    [[["", 380, 7_400, 160]]],
    [[["all_bookings", 360, 60, 20], ["", 48_400, 300, 90]]],
    [turn(n) for n in range(9)],
]


def make_day():
    """The table of the meter after this day."""
    db = sqlite3.connect(":memory:")
    db.execute(TABLE)
    dice = random.Random(9)  # the same day again every time
    normal = [[dice.choice(CHATS)["calls"]] for _ in range(300)]
    for chat, messages in enumerate(normal + STRANGE, start=1):
        for number, calls in enumerate(messages):
            for tool, read, thought, said in calls:
                price = cents(MODEL, read, thought + said)
                db.execute(
                    "INSERT INTO usage VALUES (?,?,?,?,?,?,?)",
                    [f"chat-{chat}", number, tool or "talk"]
                    + [read, thought, said, price],
                )
    return db
