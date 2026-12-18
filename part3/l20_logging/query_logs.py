"""Answer everyday questions from the JSON logs.

    python query_logs.py
"""
import json
from collections import defaultdict
from pathlib import Path

events = [json.loads(line) for line in
          Path("logs/support.jsonl").read_text().splitlines()]
runs = defaultdict(list)
for e in events:
    runs[e["invocation_id"]].append(e)

print("run  seconds  model calls  tokens  tools")
for n, (inv, evs) in enumerate(runs.items(), start=1):
    end = [e for e in evs if e["event"] == "run_end"]
    models = [e for e in evs if e["event"] == "model_end"]
    tokens = sum(e["tokens_in"] + e["tokens_out"]
                 for e in models)
    tools = " ".join(e["tool"] + ("" if e["ok"] else " (x)")
                     for e in evs if e["event"] == "tool_end")
    secs = end[0]["ms"] / 1000 if end else 0
    print(f"{n:>3}{secs:>9.1f}{len(models):>13}"
          f"{tokens:>8}  {tools}")

slow = max((e for e in events if e["event"] == "model_end"),
           key=lambda e: e["ms"])
print(f"\nslowest model call: {slow['ms']} ms"
      f" ({slow['invocation_id'][:10]}...)")
problems = [e for e in events if e.get("level") != "INFO"]
print(f"warnings and errors: {len(problems)}")
for e in problems:
    where = e.get("tool", "-")
    print(f"  {e['level']:<8}{where}: {e['error']}")
