"""Coverage of an eval set: which intents and kinds?

    python coverage.py
Also writes a stable train / validation split (for lesson 18).
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

EVALS = Path("evals")
KINDS = ["happy", "edge", "error", "adversarial"]

data = json.loads((EVALS / "full.evalset.json").read_text())
tags = json.loads((EVALS / "tags.json").read_text())
cases = data["eval_cases"]
grid = Counter((tags[c["eval_id"]]["intent"],
                tags[c["eval_id"]]["kind"])
               for c in cases)
intents = sorted({i for i, _ in grid})

header = f"{len(cases)} cases".ljust(12)
print(header + "".join(k.rjust(13) for k in KINDS))
for intent in intents:
    cells = [str(grid[(intent, k)] or ".") for k in KINDS]
    row = "".join(c.rjust(13) for c in cells)
    print(intent.ljust(12) + row)
gaps = [f"{i} x {k}" for i in intents for k in KINDS
        if not grid[(i, k)]]
print("\ngaps:", ", ".join(gaps))
risk = Counter(t["risk"] for t in tags.values())
print("risk:", dict(risk))


def bucket(eval_id):
    """Same id, same side, on every machine and every run."""
    digest = hashlib.sha256(eval_id.encode()).digest()
    number = int.from_bytes(digest[:4], "big") % 100
    return "validation" if number < 30 else "train"


for side in ("train", "validation"):
    part = [c for c in cases if bucket(c["eval_id"]) == side]
    split = dict(data, eval_set_id=side, eval_cases=part)
    out = EVALS / f"{side}.evalset.json"
    out.write_text(json.dumps(split, indent=2))
    print(f"{side}: {len(part)} cases -> {out}")
