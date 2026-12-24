"""Reads the log of PostgreSQL: which query belongs to whom?

Our code wrote the trace into each query, as a comment.
"""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path

BOX = Path(__file__).resolve().parent.parent / "pgdata"  # pg.sh
NOTE = re.compile(r"traceparent='\w\w-(\w+)-")
TOOK = re.compile(
    r"duration: ([\d.]+) ms +(\w+)[^:]*: (.*)", re.S
)
HOLDS = re.compile(r"holding the lock: (\d+)")


def lines():
    """Each line, with the time as a real time."""
    for text in open(BOX / "db.json"):
        line = json.loads(text)
        end = line["timestamp"].rsplit(" ", 1)[0]
        line["at"] = datetime.fromisoformat(end + "+00:00")
        line["all"] = text
        yield line


def queries():
    """The slowest step of each query, and each waiting."""
    last = {}  # what did each process do last?
    slowest = {}
    for line in lines():
        words, note = line["message"], NOTE.search(line["all"])
        took = TOOK.match(words)
        if took:
            last[line["pid"]] = took[3]
        if not note:
            continue
        row = {"service": "postgres", "kind": "log"}
        row |= {"trace": note[1], "at": line["at"]}
        holder = HOLDS.search(line.get("detail", ""))
        if holder and "still waiting" in words:
            other = last.get(int(holder[1]), "?")
            yield {**row, "message": f"waits for: {other}"}
        elif took:
            ms = float(took[1])
            row["at"] -= timedelta(milliseconds=ms)
            row["ms"] = ms
            row["message"] = f"{took[2]} SELECT ... FROM stock"
            old = slowest.get(note[1], row)
            slowest[note[1]] = max(
                old, row, key=lambda r: r["ms"]
            )
    yield from slowest.values()
