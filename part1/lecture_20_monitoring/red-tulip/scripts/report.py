"""What does it cost, and for whom? python -m scripts.report watch.jsonl [other.jsonl]"""

import json
import sys
from collections import defaultdict
from pathlib import Path


def read(*files) -> list[dict]:
    return [json.loads(line) for f in files for line in Path(f).read_text().splitlines()]


def table(lines: list[dict], key: str) -> dict:
    """One row for each feature, for each user or for each release."""
    rows = defaultdict(lambda: {"answers": 0, "calls": 0, "in": 0, "out": 0, "dollars": 0.0})
    for x in lines:
        row = rows[x[key]]
        if x["what"] == "answer":
            row["answers"] += 1
        if x["what"] == "model" and "broken" not in x:
            row["calls"] += 1
            row["in"] += x["tokens_in"]
            row["out"] += x["tokens_out"]
            row["dollars"] += x["dollars"]
    return dict(sorted(rows.items(), key=lambda r: -r[1]["dollars"]))


def late(numbers: list[float], part: float) -> float:
    """late(x, 0.5) is the one in the middle. late(x, 0.95): 95 of 100 were quicker."""
    numbers = sorted(numbers)
    return numbers[min(int(len(numbers) * part), len(numbers) - 1)] if numbers else 0.0


def show(lines: list[dict], key: str):
    print(f"{key:<10}{'answers':>8}{'calls each':>12}{'tokens in':>11}{'out':>6}{'$ for 1000':>12}{'share':>7}")
    rows = table(lines, key)
    total = sum(r["dollars"] for r in rows.values()) or 1
    for name, r in rows.items():
        n = r["answers"] or 1
        print(
            f"{name:<10}{r['answers']:>8}{r['calls'] / n:>12.1f}{r['in'] / n:>11.0f}{r['out'] / n:>6.0f}"
            f"{r['dollars'] / n * 1000:>12.2f}{r['dollars'] / total:>7.0%}"
        )
    print()


if __name__ == "__main__":
    LINES = read(*sys.argv[1:])
    for key in ("release", "feature", "user"):
        show(LINES, key)
    print(f"{'waiting':<16}{'middle':>8}{'95 of 100':>11}{'slowest':>9}")
    kinds = {("answer", None)} | {(x["what"], x.get("tool")) for x in LINES}
    for what, tool in sorted(kinds, key=str):
        s = [x["seconds"] for x in LINES if (x["what"], x.get("tool")) == (what, tool)]
        print(f"{tool or what:<16}{late(s, 0.5):>8.1f}{late(s, 0.95):>11.1f}{max(s, default=0):>9.1f}")
