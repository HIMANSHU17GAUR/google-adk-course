"""Invents the logs of a night with a problem. NOT real data.

python night.py       writes generated.jsonl
Do not read this file before you have found the reason!
"""

import json
import random
from datetime import datetime, timedelta

FILE = "generated.jsonl"
START = datetime.fromisoformat("2027-01-05T22:30:00+05:30")
LOCKED = range(40, 68)  # minutes after START: 23:10 to 23:38
TIMEOUT = "canceling statement due to lock timeout"
JOBS = [  # minute, service, severity, text
    (11, "page", "INFO", "new version 42 is running"),
    (22, "page", "ERROR", "guest closed the window"),
    (30, "jobs", "INFO", "daily_report starts"),
    (31, "jobs", "INFO", "daily_report is ready"),
    (39.9, "jobs", "INFO", "garden_prices starts, 1 transaction"),
    (54, "database", "INFO", "backup is ready"),
    (67.9, "jobs", "INFO", "garden_prices is ready"),
]


def one_answer(dice, minute):
    """The lines of one answer: maybe a tool, then the end."""
    hotel = dice.choice(["seaview", "garden"])
    tools = ["check_rooms", "booking", "answering", None]
    tool = dice.choices(tools, [5, 4, 2, 2])[0]
    facts = {
        "chat": f"{dice.getrandbits(32):08x}",
        "hotel": hotel,
    }
    ms = dice.randint(1200, 3900)
    if dice.random() < 0.06:  # normal, the client tries again
        yield (
            minute,
            "agent",
            "WARNING",
            "model busy (429)",
            facts,
        )
    if tool:
        stuck = tool == "booking" and hotel == "garden"
        stuck = stuck and int(minute) in LOCKED
        more = {"tool": tool, "outcome": "ok"}
        more["ms"] = dice.randint(12, 45)
        if stuck:
            more |= {
                "outcome": "error",
                "error": TIMEOUT,
                "ms": 5000,
            }
            ms += 5000
        level = "ERROR" if stuck else "INFO"
        yield minute, "agent", level, f"tool {tool}", facts | more
    more = {"outcome": "ok", "ms": ms}
    yield minute + 0.05, "page", "INFO", "answer", facts | more


def night():
    dice = random.Random(2310)
    rows = [(*job, {}) for job in JOBS]
    for _ in range(420):
        rows += one_answer(dice, dice.uniform(0, 90))
    for minute, service, severity, text, facts in sorted(
        rows, key=lambda row: row[0]
    ):
        at = START + timedelta(minutes=minute)
        yield {
            "time": at.isoformat(timespec="seconds"),
            "service": service,
            "severity": severity,
            "message": text,
            **facts,
        }


def save():
    lines = [json.dumps(line) for line in night()]
    with open(FILE, "w") as file:
        file.write("\n".join(lines) + "\n")
    return len(lines)


if __name__ == "__main__":
    print(f"generated data: {save()} lines, 22:30 to 24:00")
