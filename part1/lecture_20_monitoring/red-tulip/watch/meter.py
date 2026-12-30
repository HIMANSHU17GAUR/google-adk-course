"""Our own notebook: one line for each model call, each tool call and each answer."""

import hashlib
import json
import os
import time
from pathlib import Path

from google.adk.plugins import BasePlugin

NOTEBOOK = Path(os.getenv("NOTEBOOK", "watch.jsonl"))
PRICES = {  # dollars for one million tokens: in, out (28 December 2026)
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.8-flash": (0.75, 3.75),
}


def short(user: str) -> str:
    """We want to count people, but we don't want to know who they are."""
    return hashlib.sha256(f"red-tulip:{user}".encode()).hexdigest()[:6]


class Meter(BasePlugin):
    def __init__(self):
        super().__init__(name="meter")
        self.start = {}

    def write(self, context, what: str, **more):
        line = {
            "time": round(time.time(), 2),
            "what": what,
            "run": context.invocation_id,
            "user": short(context.user_id),
            "feature": context.state.get("feature", "?"),
            "release": os.getenv("RELEASE", "1"),
            **more,
        }
        with NOTEBOOK.open("a") as file:
            file.write(json.dumps(line) + "\n")

    def seconds(self, key) -> float:
        return round(time.perf_counter() - self.start.pop(key, time.perf_counter()), 2)

    async def before_agent_callback(self, *, agent, callback_context):
        self.start[callback_context.invocation_id] = time.perf_counter()

    async def after_agent_callback(self, *, agent, callback_context):
        seconds = self.seconds(callback_context.invocation_id)
        if self.start.pop((callback_context.invocation_id, "spoken"), None):  # no word, no answer
            self.write(callback_context, "answer", seconds=seconds)

    async def before_model_callback(self, *, callback_context, llm_request):
        self.start[callback_context.invocation_id, "model"] = time.perf_counter()
        self.start[callback_context.invocation_id, "name"] = llm_request.model

    async def after_model_callback(self, *, callback_context, llm_response):
        usage = llm_response.usage_metadata
        if llm_response.partial or not usage:
            return
        self.start[callback_context.invocation_id, "spoken"] = True
        model = self.start.get((callback_context.invocation_id, "name"))
        tokens_in = usage.prompt_token_count or 0
        tokens_out = (usage.total_token_count or 0) - tokens_in
        price_in, price_out = PRICES[model]
        self.write(
            callback_context,
            "model",
            model=model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            dollars=round((tokens_in * price_in + tokens_out * price_out) / 1_000_000, 7),
            seconds=self.seconds((callback_context.invocation_id, "model")),
        )

    async def before_tool_callback(self, *, tool, tool_args, tool_context):
        self.start[tool_context.function_call_id] = time.perf_counter()

    async def after_tool_callback(self, *, tool, tool_args, tool_context, result):
        if tool_context.function_call_id not in self.start:
            return  # the tool was broken, and we have already written that down
        ok = not (isinstance(result, dict) and "error" in result)
        seconds = self.seconds(tool_context.function_call_id)
        self.write(tool_context, "tool", tool=tool.name, ok=ok, seconds=seconds)

    async def on_tool_error_callback(self, *, tool, tool_args, tool_context, error):
        seconds = self.seconds(tool_context.function_call_id)
        self.write(
            tool_context, "tool", tool=tool.name, ok=False, broken=type(error).__name__, seconds=seconds
        )
        return {"error": "This doesn't work at the moment."}  # the agent can still answer

    async def on_model_error_callback(self, *, callback_context, llm_request, error):
        self.write(
            callback_context,
            "model",
            model=llm_request.model,
            broken=type(error).__name__,
            seconds=self.seconds((callback_context.invocation_id, "model")),
        )
