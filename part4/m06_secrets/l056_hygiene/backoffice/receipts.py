"""Action receipts: the end of every reply lists the
actions that really ran, built by code from the tool log.
The model cannot leave one out or invent one."""
from google.adk.plugins import BasePlugin
from google.genai import types

ACTIONS = {"refund", "send_email", "add_order_note"}


def describe(name, args):
    if name == "refund":
        return (f"refund {args.get('order_id')} "
                f"Rs {args.get('amount')}")
    if name == "send_email":
        return f"email to {args.get('to')}"
    return f"note on {args.get('order_id')}"


class ReceiptPlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="receipts")
        self.done = {}            # invocation id -> actions

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        ok = isinstance(result, dict) and not (
            "error" in result or "blocked" in result)
        if tool.name in ACTIONS and ok:
            self.done.setdefault(tool_context.invocation_id,
                                 []).append(
                describe(tool.name, tool_args))
        return None

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        c = llm_response.content
        if not c or not c.parts or any(p.function_call
                                       for p in c.parts):
            return None              # not the final answer
        inv = callback_context.invocation_id
        done = self.done.pop(inv, [])
        receipt = types.Part(
            text="\n\nActions taken (from the tool log): "
                 + ("; ".join(done) if done else "none"))
        new = types.Content(role=c.role,
                            parts=list(c.parts) + [receipt])
        return llm_response.model_copy(
            update={"content": new})
