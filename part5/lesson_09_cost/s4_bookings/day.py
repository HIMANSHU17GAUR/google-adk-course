"""An invented day: 200 chats at two hotels, 28 bookings.

Every chat plays one of our 8 recorded chats again. So the day
is invented, but the tokens of each chat are real.
"""

import random
import sqlite3
import tomllib
from pathlib import Path

from prices import cents

FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
BOOKING, *QUESTIONS = CHATS  # only the first one books
MODEL = "gemini-3.5-flash"
DAY = {"seaview": (100, 20), "garden": (100, 8)}


def make_day():
    """The table of our meter, and the bookings of the hotel."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE usage (chat, hotel, feature, cents)")
    db.execute("CREATE TABLE bookings (id, chat, hotel)")
    dice = random.Random(9)  # the same day again every time
    for hotel, (chats, bookings) in DAY.items():
        for number in range(chats):
            name = f"{hotel}-{number}"
            chat = dice.choice(QUESTIONS)
            if number < bookings:
                chat = BOOKING
                db.execute(
                    "INSERT INTO bookings VALUES (?, ?, ?)",
                    [f"SD-{name}", name, hotel],
                )
            write_calls(db, name, hotel, chat["calls"])
    return db


def write_calls(db, name, hotel, calls):
    feature = "talk"
    for tool, read, thought, said in calls:
        feature = tool or feature
        price = cents(MODEL, read, thought + said)
        db.execute(
            "INSERT INTO usage VALUES (?, ?, ?, ?)",
            [name, hotel, feature, price],
        )
