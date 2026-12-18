"""Send logs/support.jsonl to Cloud Logging, like Cloud Run.

    python ship_logs.py
On Cloud Run you do not need this: stdout lines are collected
and these special fields are read automatically.
"""
import json
import os
from pathlib import Path

import google.auth
from google.auth.transport.requests import AuthorizedSession

credentials, _ = google.auth.default()
PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
session = AuthorizedSession(credentials)
TRACE = "logging.googleapis.com/trace"
SPAN = "logging.googleapis.com/spanId"

entries = []
LINES = Path("logs/support.jsonl").read_text().splitlines()
for line in map(json.loads, LINES):
    entries.append({
        "timestamp": line.pop("timestamp"),
        "severity": line.pop("severity"),
        "trace": line.pop(TRACE, None),
        "spanId": line.pop(SPAN, None),
        "jsonPayload": line,
    })
reply = session.post(
    "https://logging.googleapis.com/v2/entries:write",
    json={"logName": f"projects/{PROJECT}/logs/support",
          "resource": {"type": "global"}, "entries": entries})
reply.raise_for_status()
print(f"{len(entries)} entries written to Cloud Logging, "
      "log name: support")
