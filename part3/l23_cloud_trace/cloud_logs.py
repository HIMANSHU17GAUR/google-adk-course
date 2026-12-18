"""Read our entries back from Cloud Logging, with a filter.

    python cloud_logs.py             # all, newest last
    python cloud_logs.py --warnings  # WARNING and above
Prints time, severity, event, tool and the linked trace only.
"""
import os
import sys
from datetime import datetime, timedelta, timezone

import google.auth
from google.auth.transport.requests import AuthorizedSession

credentials, _ = google.auth.default()
PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
session = AuthorizedSession(credentials)
since = datetime.now(timezone.utc) - timedelta(minutes=30)

query = (f'logName="projects/{PROJECT}/logs/support" '
         f'AND timestamp>="{since.isoformat()}"')
if "--warnings" in sys.argv:
    query += " AND severity>=WARNING"
reply = session.post(
    "https://logging.googleapis.com/v2/entries:list",
    json={"resourceNames": [f"projects/{PROJECT}"],
          "filter": query, "orderBy": "timestamp desc",
          "pageSize": 14})
reply.raise_for_status()

for entry in reversed(reply.json().get("entries", [])):
    payload = entry.get("jsonPayload", {})
    trace = entry.get("trace", "")[-8:]
    print(f"{entry['timestamp'][11:19]}  "
          f"{entry.get('severity', '-'):<8}"
          f"{payload.get('message', ''):<11}"
          f"{payload.get('tool', ''):<13}"
          f"{'trace ...' + trace if trace else ''}")
