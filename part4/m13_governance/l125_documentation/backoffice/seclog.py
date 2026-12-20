"""Security logging for agents: who asked, which tools ran
with which arguments, and what every guard decided. Content
stays out: messages are fingerprinted and measured, and
personal data in arguments is masked."""
import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from google.adk.plugins.base_plugin import BasePlugin

from . import pii

HOME = Path(__file__).resolve().parent.parent
LOG = HOME / "runs" / "security.jsonl"
UNTRUSTED = {"read_web_page", "track_parcel"}


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def masked(value):
    """Arguments without personal data, at most 160 chars.
    Email domains stay: detection needs where mail goes."""
    text = value if isinstance(value, str) else json.dumps(
        value)
    for kind, found in pii.find(text):
        keep = ("@" + found.split("@")[1]) if (
            kind == "EMAIL") else ""
        text = text.replace(found, f"<{kind}>{keep}")
    return text[:160]


def outcome(result):
    """ok, blocked, waiting or error, from a tool's result."""
    if not isinstance(result, dict):
        return "ok"
    if "blocked" in result or "blocked" in str(
            result.get("error", "")):
        return "blocked"
    if "waiting" in str(result.get("status", "")):
        return "waiting"
    if "confirmation" in str(result.get("error", "")):
        return "waiting"
    return "error" if "error" in result else "ok"


class SecurityLog(BasePlugin):
    def __init__(self, path=LOG):
        super().__init__(name="security_log")
        self.path = Path(path)
        self.path.parent.mkdir(exist_ok=True)
        self.started = {}

    def write(self, ctx, event, severity="info", **fields):
        record = {
            "time": datetime.now(timezone.utc).isoformat(
                timespec="milliseconds"),
            "event": event, "severity": severity,
            "user": ctx.user_id, "session": ctx.session.id,
            "invocation": ctx.invocation_id, **fields}
        with self.path.open("a") as f:
            f.write(json.dumps(record) + "\n")

    async def before_run_callback(self, *,
                                  invocation_context):
        self.started[invocation_context.invocation_id] = (
            time.time(), Counter())
        self.write(invocation_context, "run.start",
                   app=invocation_context.app_name)

    async def on_user_message_callback(self, *,
                                       invocation_context,
                                       user_message):
        text = " ".join(p.text or "" for p in
                        user_message.parts or [])
        kinds = Counter(k for k, _ in pii.find(text))
        self.write(invocation_context, "user.message",
                   fingerprint=fingerprint(text),
                   length=len(text), personal=dict(kinds))

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        self.write(tool_context, "tool.call", tool=tool.name,
                   args=masked(tool_args),
                   agent=tool_context.agent_name)

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        how = outcome(result)
        _, seen = self.started.get(
            tool_context.invocation_id, (0, Counter()))
        seen[how] += 1
        level = "info" if how == "ok" else "notice"
        extra = {"untrusted": True} if (
            tool.name in UNTRUSTED and how == "ok") else {}
        self.write(tool_context, "tool.result", level,
                   tool=tool.name, outcome=how,
                   size=len(json.dumps(result, default=str)),
                   **extra)

    async def on_tool_error_callback(self, *, tool, tool_args,
                                     tool_context, error):
        self.write(tool_context, "tool.error", "warning",
                   tool=tool.name, error=type(error).__name__)

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        usage = llm_response.usage_metadata
        calls = [p.function_call.name for p in
                 (llm_response.content.parts or [])
                 if p.function_call] if (
            llm_response.content) else []
        if usage or calls:
            self.write(callback_context, "model.reply",
                       tokens=getattr(usage,
                                      "total_token_count", 0),
                       asks_for=calls)

    async def after_run_callback(self, *, invocation_context):
        start, seen = self.started.pop(
            invocation_context.invocation_id, (time.time(),
                                               Counter()))
        self.write(invocation_context, "run.end",
                   seconds=round(time.time() - start, 2),
                   outcomes=dict(seen))
