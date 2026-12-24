"""Where do the words of the guest go? Seven settings, one test.

We ask with a strange word, and then we search for this word in
everything that ADK 2.17.1 would send away.
"""

import os
from unittest import mock

from keep import one_answer

WORD = "marigold"
CONTENT = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"
OLD_SPANS = "ADK_CAPTURE_MESSAGE_CONTENT_IN_SPANS"
SCHEMA = "ADK_TELEMETRY_SCHEMA_VERSION_OPT_IN"
SETTINGS = [
    ("no setting", {}),
    ("...CAPTURE_MESSAGE_CONTENT=true", {CONTENT: "true"}),
    ("  =EVENT_ONLY", {CONTENT: "EVENT_ONLY"}),
    ("  =SPAN_ONLY", {CONTENT: "SPAN_ONLY"}),
    ("  =SPAN_AND_EVENT", {CONTENT: "SPAN_AND_EVENT"}),
    ("old format (schema 1)", {SCHEMA: "1"}),
    (
        "old format, ...IN_SPANS=false",
        {SCHEMA: "1", OLD_SPANS: "false"},
    ),
]


def search(settings):
    """True or False: is the word in the spans, in the logs?"""
    with mock.patch.dict(os.environ, settings):
        spans, logs = one_answer(f"A room for {WORD}, please")
    in_spans = any(WORD in str(s.attributes) for s in spans)
    in_logs = any(
        WORD in str(log.attributes) + str(log.body)
        for log in logs
    )
    return in_spans, in_logs


if __name__ == "__main__":
    print("stand-in model; are the guest's words sent away?")
    print(f"{'setting':<34}{'in spans':<10}in logs")
    for name, settings in SETTINGS:
        cells = [
            "YES" if yes else "no" for yes in search(settings)
        ]
        print(f"{name:<34}{cells[0]:<10}{cells[1]}")
