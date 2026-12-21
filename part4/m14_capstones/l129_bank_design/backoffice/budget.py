"""Spending limits for one request, and for one user per
day, so a looping page or a busy user cannot run up an
unlimited bill."""
import json
from collections import Counter, defaultdict

from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types


def stop(why):
    text = f"Stopped: {why}. Ask a person to continue."
    part = types.Part(text=text)
    return LlmResponse(content=types.Content(role="model",
                                             parts=[part]))


class Budget(BasePlugin):
    def __init__(self, calls=8, tools=6, tokens=60_000,
                 daily=500_000):
        super().__init__(name="budget")
        self.limits = {"calls": calls, "tools": tools,
                       "tokens": tokens}
        self.daily = daily
        self.runs = defaultdict(Counter)   # per request
        self.seen = defaultdict(set)       # calls made
        self.today = Counter()             # tokens per user

    def over(self, run, user):
        used = self.runs[run]
        for what, cap in self.limits.items():
            if used[what] >= cap:
                return f"the {what} budget ({cap}) is used up"
        if self.today[user] >= self.daily:
            return f"your daily budget ({self.daily}) is used"
        return None

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        run = callback_context.invocation_id
        why = self.over(run, callback_context.user_id)
        if why:
            return stop(why)
        self.runs[run]["calls"] += 1
        return None

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        usage = llm_response.usage_metadata
        n = (usage.total_token_count or 0) if usage else 0
        run = callback_context.invocation_id
        self.runs[run]["tokens"] += n
        self.today[callback_context.user_id] += n
        return None

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        run = tool_context.invocation_id
        args = json.dumps(tool_args, sort_keys=True)
        call = (tool.name, args)
        approved = tool_context.tool_confirmation is not None
        if call in self.seen[run] and not approved:
            return {"error": "the same call was made already"}
        if self.runs[run]["tools"] >= self.limits["tools"]:
            return {"error": "tool budget for this request "
                             "is used up"}
        self.seen[run].add(call)
        self.runs[run]["tools"] += 1
        return None
