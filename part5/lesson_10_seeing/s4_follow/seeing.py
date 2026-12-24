"""Both processes start like this: spans and logs in one file."""

import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

FOLDER = Path(__file__).parent / "seen"


def clock(seconds):
    now = datetime.fromtimestamp(seconds, UTC)
    return now.isoformat(timespec="milliseconds")


def span_line(service):
    """A function that writes one span as one line of JSON."""

    def write(span):
        took = (span.end_time - span.start_time) / 1e6
        line = {
            "kind": "span",
            "service": service,
            "time": clock(span.start_time / 1e9),
            "message": span.name,
            "trace": f"{span.context.trace_id:032x}",
            "ms": round(took, 1),
        }
        return json.dumps(line) + "\n"

    return write


class LogLine(logging.Formatter):
    def __init__(self, service):
        super().__init__()
        self.service = service

    def format(self, record):
        span = trace.get_current_span().get_span_context()
        line = {
            "kind": "log",
            "service": self.service,
            "severity": record.levelname,
            "time": clock(record.created),
            "message": record.getMessage(),
            "trace": f"{span.trace_id:032x}",
            **getattr(record, "facts", {}),
        }
        return json.dumps(line)


def start(service):
    FOLDER.mkdir(exist_ok=True)
    file = open(FOLDER / f"{service}.jsonl", "a", buffering=1)
    out = ConsoleSpanExporter(
        out=file, formatter=span_line(service)
    )
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(out))
    trace.set_tracer_provider(provider)
    paper = logging.StreamHandler(file)
    paper.setFormatter(LogLine(service))
    log = logging.getLogger("staydesk")
    log.addHandler(paper)
    log.setLevel(logging.INFO)
    return log
