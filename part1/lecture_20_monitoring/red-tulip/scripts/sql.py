"""Questions to the notebook in SQL: python -m scripts.sql new.jsonl "SELECT ..." """

import sqlite3
import sys

from scripts.report import read

COLUMNS = ["what", "run", "user", "feature", "release", "tool", "seconds", "ok", "broken", "tokens_in", "dollars"]

table = sqlite3.connect(":memory:")  # a small database that lives only until the end of this script
table.execute(f"CREATE TABLE notebook ({', '.join(COLUMNS)})")
for x in read(sys.argv[1]):
    table.execute(f"INSERT INTO notebook VALUES ({', '.join('?' * len(COLUMNS))})", [x.get(c) for c in COLUMNS])

answer = table.execute(sys.argv[2])
print("  ".join(f"{c[0]:<12}" for c in answer.description))
for row in answer:
    print("  ".join(f"{round(v, 5) if isinstance(v, float) else v!s:<12}" for v in row))
