"""Shows only the wrong answers of a report: python -m scripts.failed fifty_1_gemini-3.5-flash-lite"""

import json
import sys
from pathlib import Path

report = json.loads((Path(__file__).parents[1] / f"reports/{sys.argv[1]}.json").read_text())
for row in report:
    if not row["right"]:
        marks = [name for name in ("tools", "numbers", "words") if not row[name]]
        print(f"\n{row['id']}  wrong: {', '.join(marks)}")
        print("  did     ", ", ".join(f"{name}{tuple(v.values())}" for name, v in row["calls"]) or "-")
        print("  answered", " ".join(row["text"].split()))
        print("  judge   ", row["why"])
