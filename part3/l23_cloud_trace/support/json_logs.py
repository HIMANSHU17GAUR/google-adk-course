"""One JSON line per event, in the format Cloud Logging reads.

On Cloud Run or GKE, print these lines to stdout and Cloud
Logging picks them up. Personal data is masked first.
"""
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types
from opentelemetry import trace

NO_USAGE = types.GenerateContentResponseUsageMetadata()

LOG_FILE = Path(os.environ.get("SUPPORT_LOG",
                               "logs/support.jsonl"))
PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", "")
TRACE = "logging.googleapis.com/trace"
SPAN = "logging.googleapis.com/spanId"
MASKS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
    (re.compile(r"(\+91[\s-]?)?\b\d{5}[\s-]?\d{5}\b"),
     "[phone]"),
    (re.compile(r"\b(?:\d[\s-]?){13,16}\b"), "[card]"),
]


def redact(value):
    """Mask emails, phone and card numbers in any text."""
    if isinstance(value, str):
        for pattern, label in MASKS:
            value = pattern.sub(label, value)
        return value[:300]
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def trace_ids():
    """Cloud Logging's fields: link a line to its trace."""
    span = trace.get_current_span().get_span_context()
    if not span.is_valid:
        return {}
    trace_id = format(span.trace_id, "032x")
    return {TRACE: f"projects/{PROJECT}/traces/{trace_id}",
            SPAN: format(span.span_id, "016x")}


class JsonLogPlugin(BasePlugin):
    """Writes run, model and tool events as JSON lines."""

    def __init__(self):
        super().__init__(name="json_logs")
        self.started = {}
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event, ctx, level="INFO", **fields):
        line = {
            "timestamp": datetime.now(timezone.utc).isoformat(
                timespec="milliseconds"),
            "severity": level,
            "message": event,
            "invocation_id": ctx.invocation_id,
            "session_id": ctx.session.id,
            **trace_ids(),
            **fields,
        }
        with LOG_FILE.open("a") as f:
            f.write(json.dumps(redact(line)) + "\n")

    async def before_run_callback(self, *,
                                  invocation_context):
        ctx = invocation_context
        self.started[ctx.invocation_id] = time.perf_counter()
        text = " ".join(p.text or "" for p in
                        ctx.user_content.parts or [])
        self.write("run_start", ctx, user_text=text)

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        key = ("model", callback_context.invocation_id)
        self.started[key] = time.perf_counter()

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        key = ("model", callback_context.invocation_id)
        start = self.started.pop(key, time.perf_counter())
        ms = (time.perf_counter() - start) * 1000
        usage = llm_response.usage_metadata or NO_USAGE
        out = ((usage.candidates_token_count or 0)
               + (usage.thoughts_token_count or 0))
        self.write("model_end", callback_context,
                   ms=round(ms), tokens_out=out,
                   tokens_in=usage.prompt_token_count or 0)

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        key = ("tool", tool_context.function_call_id)
        self.started[key] = time.perf_counter()

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        key = ("tool", tool_context.function_call_id)
        start = self.started.pop(key, time.perf_counter())
        ms = (time.perf_counter() - start) * 1000
        ok = "error" not in result
        level = "INFO" if ok else "WARNING"
        self.write("tool_end", tool_context, level,
                   tool=tool.name, args=tool_args,
                   ms=round(ms, 1), ok=ok,
                   error=result.get("error"))

    async def on_tool_error_callback(self, *, tool, tool_args,
                                     tool_context, error):
        self.write("tool_crash", tool_context, "ERROR",
                   tool=tool.name, args=tool_args,
                   error=repr(error))

    async def on_model_error_callback(self, *,
                                      callback_context,
                                      llm_request, error):
        self.write("model_error", callback_context, "ERROR",
                   error=repr(error))

    async def after_run_callback(self, *, invocation_context):
        ctx = invocation_context
        start = self.started.pop(ctx.invocation_id)
        ms = (time.perf_counter() - start) * 1000
        self.write("run_end", ctx, ms=round(ms))
