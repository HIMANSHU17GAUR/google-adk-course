"""Business metrics: numbers the support team cares about.

ADK already measures durations and tokens. This plugin adds
refunds and the times a tool said no.
"""
from google.adk.plugins.base_plugin import BasePlugin
from opentelemetry import metrics

meter = metrics.get_meter("support")
refusals = meter.create_counter(
    "support.tool.refusals", unit="{call}",
    description="Tool calls that returned an error.")
refunds = meter.create_counter(
    "support.refunds", unit="{refund}",
    description="Refunds paid automatically.")
refunded = meter.create_counter(
    "support.refunded", unit="INR",
    description="Rupees refunded automatically.")


class BusinessMetricsPlugin(BasePlugin):
    """Counts refunds and refusals, by tool."""

    def __init__(self):
        super().__init__(name="business_metrics")

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        if "error" in result:
            refusals.add(1, {"tool": tool.name})
        elif tool.name == "refund":
            refunds.add(1)
            refunded.add(result["refunded"])
