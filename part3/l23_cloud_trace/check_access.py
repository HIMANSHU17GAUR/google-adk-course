"""Can this account send traces and logs to Google Cloud?

    python check_access.py
Sends one test span and one dry-run log entry. Prints only
the result and the role to ask for: no ids, no URLs.
"""
import os
import re
import secrets
import time

import google.auth
from google.auth.transport.requests import AuthorizedSession

credentials, _ = google.auth.default()
PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
session = AuthorizedSession(credentials)
ROLES = {
    "telemetry.traces.write": "Cloud Trace Agent "
                              "(roles/cloudtrace.agent)",
    "logging.logEntries.create": "Logs Writer "
                                 "(roles/logging.logWriter)",
}


def report(service, reply):
    if reply.ok:
        print(f"{service:<15}allowed")
        return
    found = re.search(r"Permission '([\w.]+)' denied",
                      reply.text)
    permission = (found[1] if found
                  else f"HTTP {reply.status_code}")
    print(f"{service:<15}denied: {permission}")
    if permission in ROLES:
        print(f"{'':<15}ask for: {ROLES[permission]}")


now = time.time_ns()
span = {"traceId": secrets.token_hex(16),
        "spanId": secrets.token_hex(8),
        "name": "access_check",
        "startTimeUnixNano": str(now - 10**6),
        "endTimeUnixNano": str(now)}
project = {"key": "gcp.project_id",
           "value": {"stringValue": PROJECT}}
report("Cloud Trace", session.post(
    "https://telemetry.googleapis.com/v1/traces",
    json={"resourceSpans": [{
        "resource": {"attributes": [project]},
        "scopeSpans": [{"spans": [span]}]}]}))

report("Cloud Logging", session.post(
    "https://logging.googleapis.com/v2/entries:write",
    json={"logName": f"projects/{PROJECT}/logs/support",
          "resource": {"type": "global"}, "dryRun": True,
          "entries": [{"jsonPayload": {"event": "check"}}]}))
