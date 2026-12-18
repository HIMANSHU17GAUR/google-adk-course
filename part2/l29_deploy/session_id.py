"""Reads the create-session reply; prints the session id."""
import json
import sys

print(json.load(sys.stdin)["output"]["id"])
