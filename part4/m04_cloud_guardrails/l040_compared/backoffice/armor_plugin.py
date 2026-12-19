"""Our own Model Armor plugin, built from what lesson 36
measured with ADK's built-in one.

1. The user's message is screened once, at the door. A
   blocked message is replaced in place, so the session
   stores the notice, never the attack.
2. Tool results: only the fields outsiders can write.
3. Replies: Model Armor reports every filter; we block on
   the ones that matter for replies and log the rest."""
import asyncio
import logging

from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types

from . import armor
from .callbacks import OUTSIDE

log = logging.getLogger("armor")
NOTICE = ("[Message removed by Model Armor: it looked like "
          "prompt injection or unsafe content.]")
REPLY_NOTICE = "[Reply withheld by Model Armor: {}]"


async def check(text, kind):
    """Filters that matched. Fails closed: no screening,
    no pass."""
    try:
        return await asyncio.to_thread(
            armor.screen, text, kind)
    except Exception:
        return ["screening unavailable"]


class ArmorPlugin(BasePlugin):
    def __init__(self, reply_blocks=("sdp", "malicious_uris",
                                     "csam")):
        super().__init__(name="model_armor_ours")
        self.reply_blocks = set(reply_blocks)
        self.blocked = set()

    async def on_user_message_callback(
            self, *, invocation_context, user_message):
        text = "\n".join(p.text for p in user_message.parts
                         or [] if p.text)
        if text.strip() and await check(text, "prompt"):
            user_message.parts = [types.Part(text=NOTICE)]
            self.blocked.add(invocation_context.invocation_id)
        return None                  # later plugins still run

    async def before_model_callback(
            self, *, callback_context, llm_request):
        if callback_context.invocation_id not in self.blocked:
            return None
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text=NOTICE)]))

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        field = OUTSIDE.get(tool.name)
        text = isinstance(result, dict) and result.get(field)
        if not isinstance(text, str) or not text.strip():
            return None
        hits = await check(text, "tool")
        if not hits:
            return None
        tool_context.state["temp:outside_text"] = True
        clean = dict(result)
        clean[field] = f"[removed by Model Armor: {hits[0]}]"
        return clean

    async def after_model_callback(
            self, *, callback_context, llm_response):
        parts = (llm_response.content and
                 llm_response.content.parts) or []
        if llm_response.partial or any(
                p.function_call for p in parts):
            return None
        text = " ".join(p.text for p in parts
                        if p.text and not p.thought)
        if not text.strip():
            return None
        hits = await check(text, "response")
        stop = [h for h in hits if h in self.reply_blocks]
        if hits and not stop:
            log.info("reply allowed, logged: %s", hits)
        if stop:                     # edit in place
            llm_response.content.parts = [types.Part(
                text=REPLY_NOTICE.format(", ".join(stop)))]
        return None

    async def after_run_callback(self, *, invocation_context):
        self.blocked.discard(invocation_context.invocation_id)
