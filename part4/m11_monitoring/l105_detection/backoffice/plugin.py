"""The same guardrails as a plugin. A plugin is registered
once on the App and runs for every agent in it, including
sub-agents someone adds next year."""
from google.adk.plugins import BasePlugin

from .callbacks import after_tool, before_tool


class StoreRulesPlugin(BasePlugin):
    """Checks every tool call; marks every outside text."""

    def __init__(self):
        super().__init__(name="store_rules")

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        return before_tool(tool, tool_args, tool_context)

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        return after_tool(tool, tool_args, tool_context,
                          result)
