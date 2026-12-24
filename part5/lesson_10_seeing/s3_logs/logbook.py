"""A plugin: one line for each tool, and one for each answer.

Every line says which chat, who, what, how it ended, and how
long it took. It never has the words of the guest.
"""

import logging
import time

from as_json import nickname
from google.adk.plugins import BasePlugin

log = logging.getLogger("staydesk")
LEVEL = {
    "ok": logging.INFO,
    "no": logging.WARNING,  # the tool said: this is not possible
    "error": logging.ERROR,  # the tool is broken
}


class Logbook(BasePlugin):
    def __init__(self):
        super().__init__(name="logbook")
        self.began = {}

    def begin(self, key):
        self.began[key] = time.perf_counter()

    def write(self, words, ctx, key, outcome, **facts):
        ms = (time.perf_counter() - self.began.pop(key)) * 1000
        facts = {
            "chat": ctx.session.id[:8],
            "guest": nickname(ctx.session.user_id),
            **facts,
            "outcome": outcome,
            "ms": round(ms),
        }
        log.log(LEVEL[outcome], words, extra={"facts": facts})

    async def before_run_callback(self, *, invocation_context):
        self.begin(invocation_context.invocation_id)

    async def after_run_callback(self, *, invocation_context):
        ctx = invocation_context
        self.write("answer", ctx, ctx.invocation_id, "ok")

    async def on_run_error_callback(
        self, *, invocation_context, error
    ):
        ctx, kind = invocation_context, type(error).__name__
        self.write(
            "answer", ctx, ctx.invocation_id, "error", error=kind
        )

    async def before_tool_callback(self, *, tool_context, **_):
        self.begin(tool_context.function_call_id)

    async def after_tool_callback(
        self, *, tool, tool_context, result, **_
    ):
        ctx, key = tool_context, tool_context.function_call_id
        bad = isinstance(result, dict) and "error" in result
        self.write(
            f"tool {tool.name}",
            ctx,
            key,
            "no" if bad else "ok",
            tool=tool.name,
        )

    async def on_tool_error_callback(
        self, *, tool, tool_context, error, **_
    ):
        self.write(
            f"tool {tool.name}",
            tool_context,
            tool_context.function_call_id,
            "error",
            tool=tool.name,
            error=type(error).__name__,
        )
