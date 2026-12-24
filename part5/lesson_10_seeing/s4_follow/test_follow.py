"""Does the trace survive each step? No server is needed."""

import json
import tempfile
from pathlib import Path

import db_log
import seeing
from desk import SQL, signed, tracer
from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry import propagate, trace

seeing.FOLDER = Path(tempfile.mkdtemp())
seeing.start("test")
app = FastAPI()


@app.get("/")
def number():
    now = trace.get_current_span().get_span_context()
    return now.trace_id


def test_the_agent_goes_on_with_the_trace():
    with tracer.start_as_current_span("page") as span:
        headers = {}
        propagate.inject(headers)
        ours = span.get_span_context().trace_id
    web = TestClient(app)
    assert web.get("/", headers=headers).json() == ours
    assert web.get("/").json() != ours  # no header: a new trace


def test_the_query_has_the_trace():
    assert signed(SQL) == SQL  # nobody is looking
    with tracer.start_as_current_span("look") as span:
        number = f"{span.get_span_context().trace_id:032x}"
        assert db_log.NOTE.search(signed(SQL))[1] == number


def test_who_holds_the_lock(tmp_path, monkeypatch):
    note = "SELECT 1 /*traceparent='00-abc123-def-01'*/"
    base = {"timestamp": "2026-12-24 17:40:00.500 UTC"}
    texts = [
        {
            "pid": 1,
            "message": "duration: 0.1 ms  statement: LOCK t",
        },
        {
            "pid": 2,
            "message": "process 2 still waiting for a lock",
            "detail": "Process holding the lock: 1.",
            "statement": note,
        },
        {
            "pid": 2,
            "message": f"duration: 9.5 ms  parse x: {note}",
        },
        {
            "pid": 2,
            "message": f"duration: 0.1 ms  bind x: {note}",
        },
    ]
    lines = [json.dumps({**base, **text}) for text in texts]
    (tmp_path / "db.json").write_text("\n".join(lines))
    monkeypatch.setattr(db_log, "BOX", tmp_path)
    rows = list(db_log.queries())
    assert [row["message"] for row in rows] == [
        "waits for: LOCK t",
        "parse SELECT ... FROM stock",
    ]
    assert {row["trace"] for row in rows} == {"abc123"}
