"""One line of JSON for each thing that happened."""

import hashlib
import hmac
import json
import logging
import os
from datetime import UTC, datetime

from opentelemetry import trace

KEY = os.environ.get("GUEST_KEY", "only-for-the-lab").encode()
PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", "my-project")
CLOUD = "logging.googleapis.com/"  # Cloud Logging knows these


def nickname(guest):
    """Always the same for one guest, but it is not the guest."""
    code = hmac.new(KEY, guest.lower().encode(), hashlib.sha256)
    return "g_" + code.hexdigest()[:12]


class AsJson(logging.Formatter):
    def format(self, record):
        now = datetime.fromtimestamp(record.created, UTC)
        line = {
            "severity": record.levelname,
            "time": now.isoformat(timespec="milliseconds"),
            "message": record.getMessage(),
        }
        line.update(where_we_are())
        line.update(getattr(record, "facts", {}))
        if record.exc_info:  # the kind of the error, not its text
            line["error"] = record.exc_info[0].__name__
        return json.dumps(line)


def where_we_are():
    """The trace and the span that are open at this moment."""
    span = trace.get_current_span().get_span_context()
    if not span.is_valid:
        return {}
    number = f"{span.trace_id:032x}"
    return {
        CLOUD + "trace": f"projects/{PROJECT}/traces/{number}",
        CLOUD + "spanId": f"{span.span_id:016x}",
    }


def start(stream=None):
    """From now on, every logger writes JSON to this stream."""
    paper = logging.StreamHandler(stream)
    paper.setFormatter(AsJson())
    logging.root.handlers = [paper]
    logging.root.setLevel(logging.INFO)
