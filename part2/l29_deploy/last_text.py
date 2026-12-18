"""Prints the text parts from a stream of JSON events."""
import json
import sys

for raw in sys.stdin:
    raw = raw.strip().removeprefix("data:").strip()
    if not raw.startswith("{"):
        continue
    event = json.loads(raw)
    if event.get("author") == "reader":
        continue
    for part in (event.get("content") or {}).get("parts", []):
        if "text" in part:
            print("   CLOUD:", part["text"])
