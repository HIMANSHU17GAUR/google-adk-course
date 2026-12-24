"""Our own number: every tool call, with three labels."""

from google.adk.plugins import BasePlugin
from opentelemetry import metrics

meter = metrics.get_meter("staydesk")
calls = meter.create_counter("staydesk.tool.calls")


class CountTools(BasePlugin):
    def count(self, tool, tool_args, outcome):
        room = tool_args.get("room_type", "none")
        labels = {
            "tool": tool.name,
            "hotel": room.split("-")[0],  # garden, seaview
            "outcome": outcome,
        }
        calls.add(1, labels)

    async def after_tool_callback(
        self, *, tool, tool_args, result, **_
    ):
        bad = isinstance(result, dict) and "error" in result
        self.count(tool, tool_args, "no" if bad else "ok")

    async def on_tool_error_callback(
        self, *, tool, tool_args, **_
    ):
        self.count(tool, tool_args, "error")
