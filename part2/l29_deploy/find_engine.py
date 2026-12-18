"""Reads the engine list; prints the id of ours."""
import json
import sys

engines = json.load(sys.stdin).get("reasoningEngines", [])
for engine in engines:
    if engine["displayName"] == "adk-course-refund":
        print(engine["name"].split("/")[-1])
        break
