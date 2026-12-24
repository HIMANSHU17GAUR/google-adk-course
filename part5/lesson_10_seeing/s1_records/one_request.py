"""Keep the words of ONE request, and of no other.

The setting for the whole program stays off. Only our own test
guest is recorded. The lock stops even that.
"""

import os
from unittest import mock

from google.adk.agents.run_config import RunConfig
from google.adk.telemetry import (
    ContentCapturingMode,
    TelemetryConfig,
)
from keep import one_answer

WORD = "marigold"
LOCK = "ADK_TELEMETRY_IGNORE_RUN_CONFIG"


def record():
    """The settings for a request that we want to read later."""
    mode = ContentCapturingMode.SPAN_AND_EVENT
    telemetry = TelemetryConfig(capture_message_content=mode)
    return RunConfig(telemetry=telemetry)


def search(run_config=None):
    """Is the word in the spans, and in the logs?"""
    spans, logs = one_answer(
        f"A room for {WORD}, please", run_config=run_config
    )
    in_spans = any(WORD in str(s.attributes) for s in spans)
    in_logs = any(
        WORD in str(x.attributes) + str(x.body) for x in logs
    )
    return ["YES" if yes else "no" for yes in (in_spans, in_logs)]


if __name__ == "__main__":
    print("stand-in model; are the guest's words sent away?")
    print(f"{'request':<34}{'in spans':<10}in logs")
    rows = [("a normal guest", search())]
    rows.append(("our test guest", search(record())))
    rows.append(("the next normal guest", search()))
    with mock.patch.dict(os.environ, {LOCK: "true"}):
        rows.append(("our test guest, with the lock", search(record())))
    for name, (one, two) in rows:
        print(f"{name:<34}{one:<10}{two}")
