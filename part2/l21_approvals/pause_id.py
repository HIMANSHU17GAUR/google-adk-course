"""Reads /run output; prints the pending request's id."""
import json
import sys

for event in json.load(sys.stdin):
    for part in event.get("content", {}).get("parts", []):
        call = part.get("functionCall")
        if call and call["name"] == "adk_request_input":
            print(call["id"])
