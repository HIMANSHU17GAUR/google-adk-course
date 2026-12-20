"""A local stand-in for Agent Gateway's ideas, applied to tool
calls: a registry of approved destinations, allow policies
per agent identity (default deny), one "semantic" rule, and
dry-run or enforce. The real gateway runs in the network."""
import json
from pathlib import Path

from google.adk.plugins.base_plugin import BasePlugin

HOME = Path(__file__).resolve().parent.parent
LOG = HOME / "runs" / "gateway.jsonl"
REGISTRY = {   # approved destinations and their attributes
    "get_order": {"kind": "api", "read_only": True},
    "read_web_page": {"kind": "web", "read_only": True,
                      "untrusted": True},
    "send_email": {"kind": "api", "read_only": False},
    "rates_get_rate": {"kind": "mcp", "read_only": True},
}
ALLOW = {      # agent identity -> destinations it may use
    "backoffice": {"get_order", "read_web_page", "send_email",
                   "rates_get_rate"},
    "reader": {"read_web_page"},
}


def outside(args):
    to = str((args or {}).get("to", "")).lower()
    return bool(to) and not to.endswith("@shop.example")


def decide(agent, tool, args, history):
    """None to allow, or the reason to refuse."""
    if tool not in REGISTRY:
        return "not in the registry"
    if tool not in ALLOW.get(agent, set()):
        return f"no policy lets {agent} use {tool}"
    # Semantic rule: no email outside the company after
    # reading untrusted content in the same turn.
    read_untrusted = any(REGISTRY.get(t, {}).get("untrusted")
                         for t in history)
    if (tool == "send_email" and read_untrusted
            and outside(args)):
        return "outside email after untrusted content"
    return None


class GatewayPlugin(BasePlugin):
    def __init__(self, mode="dry-run"):
        super().__init__(name="gateway")
        self.mode, self.history = mode, {}

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        turn = tool_context.invocation_id
        seen = self.history.setdefault(turn, [])
        agent = tool_context.agent_name
        why = decide(agent, tool.name, tool_args, seen)
        seen.append(tool.name)
        record = {"mode": self.mode, "agent": agent,
                  "tool": tool.name, "refused": why}
        with LOG.open("a") as f:
            f.write(json.dumps(record) + "\n")
        if why and self.mode == "enforce":
            return {"error": f"blocked by gateway: {why}"}
        return None
