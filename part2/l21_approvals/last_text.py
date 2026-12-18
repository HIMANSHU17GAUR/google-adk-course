"""Reads /run output; prints the final text message."""
import json
import sys

texts = [p["text"] for e in json.load(sys.stdin)
         for p in e.get("content", {}).get("parts", [])
         if p.get("text")]
print("   result:", texts[-1] if texts else "(none)")
