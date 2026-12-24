"""Invents the logs of one evening. This is NOT real data.

2,000 chats from 18:00 to 24:00, always the same ones. One
problem is hidden in it. Can you see it in the numbers?
"""

import json
import random
from datetime import datetime, timedelta

FILE = "evening.jsonl"
DAY = datetime.fromisoformat("2027-01-05T00:00:00+05:30")
CHATS = {18: 250, 19: 380, 20: 480, 21: 420, 22: 300, 23: 170}
TOOLS = ["check_rooms", "answering", "booking", "hand_over", None]
OFTEN = [50, 20, 8, 3, 19]
SECONDS = dict(zip(TOOLS, [2.7, 7.8, 3.4, 1.6, 1.4]))  # usual
SECRET = ("21:10", 0.6)  # from when, and how often it fails


def risk(at, hotel, tool, secret):
    """How often does this tool fail at this time?"""
    start, often = secret
    bad = hotel == "garden" and tool == "check_rooms"
    return often if bad and f"{at:%H:%M}" >= start else 0.0015


def one_answer(dice, at, chat, hotel, tool, secret):
    """Yields the log lines of one answer."""
    ms = 1000 * SECONDS[tool] * dice.lognormvariate(0, 0.25)
    failed = dice.random() < risk(at, hotel, tool, secret)
    failed = failed and tool is not None
    if failed:
        ms += 8000  # we waited for the database, for nothing
    end = at + timedelta(milliseconds=ms)

    def line(message, at, bad, ms, **more):
        return {
            "severity": "ERROR" if bad else "INFO",
            "time": at.isoformat(timespec="milliseconds"),
            "message": message,
            "chat": chat,
            "hotel": hotel,
            **more,
            "outcome": "error" if bad else "ok",
            "ms": round(ms),
        }

    if tool:
        took = 8000 if failed else dice.randint(15, 40)
        done = end - timedelta(seconds=1.3)
        yield line(f"tool {tool}", done, failed, took, tool=tool)
    # The agent says sorry when a tool fails. That is an answer!
    yield line("answer", end, dice.random() < 0.001, ms)
    if failed and tool != "hand_over" and dice.random() < 0.5:
        later = end + timedelta(seconds=20)
        yield from one_answer(
            dice, later, chat, hotel, "hand_over", secret
        )


def evening(seed=2027, secret=SECRET, day=DAY):
    """All lines of an evening, in the order of the clock."""
    dice = random.Random(seed)
    lines = []
    for hour, chats in CHATS.items():
        for _ in range(chats):
            at = day + timedelta(
                hours=hour + 0.95 * dice.random()
            )
            chat = f"{dice.getrandbits(32):08x}"
            hotel = dice.choices(["seaview", "garden"], [7, 3])[0]
            for tool in dice.choices(
                TOOLS, OFTEN, k=dice.randint(1, 3)
            ):
                lines += one_answer(
                    dice, at, chat, hotel, tool, secret
                )
                at += timedelta(seconds=dice.randint(30, 90))
    return sorted(lines, key=lambda line: line["time"])


def save():
    lines = evening()
    with open(FILE, "w") as file:
        file.writelines(json.dumps(line) + "\n" for line in lines)
    return len(lines)


if __name__ == "__main__":
    print(f"generated data: 2,000 chats, {save():,} log lines")
