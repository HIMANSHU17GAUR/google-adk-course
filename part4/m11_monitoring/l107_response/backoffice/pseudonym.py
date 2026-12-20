"""Pseudonymisation at the model boundary. The model sees
tokens like [EMAIL_1] instead of personal data; tools, logs
of actions, and the staff member see real values. The token
table lives in a vault on our server, per session, never in
the prompt or the session store."""
import re

from google.adk.plugins.base_plugin import BasePlugin

from . import pii

KINDS = "EMAIL|PHONE|CARD|PAN|AADHAAR|PERSON"
TOKEN = re.compile(rf"\[(?:{KINDS})_\d+\]")


class Vault:
    def __init__(self):
        self.tables = {}                 # session id -> table

    def tokenise(self, sid, text):
        table = self.tables.setdefault(sid, {})
        for kind, value in pii.find(text):
            if value not in table:
                n = sum(t.startswith(f"[{kind}_")
                        for t in table.values()) + 1
                table[value] = f"[{kind}_{n}]"
            text = text.replace(value, table[value])
        return text

    def reveal(self, sid, text):
        table = self.tables.get(sid, {})
        back = {t: v for v, t in table.items()}
        return TOKEN.sub(lambda m: back.get(m[0], m[0]), text)


def walk(obj, fn):
    """Apply fn to every string inside dicts and lists."""
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, dict):
        return {k: walk(v, fn) for k, v in obj.items()}
    if isinstance(obj, list):
        return [walk(v, fn) for v in obj]
    return obj


def sid(ctx):
    return ctx._invocation_context.session.id


class PseudonymPlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="pseudonym")
        self.vault = Vault()

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        hide = lambda s: self.vault.tokenise(  # noqa: E731
            sid(callback_context), s)
        contents = [c.model_copy(deep=True)
                    for c in llm_request.contents]
        parts = [p for c in contents for p in c.parts or []]
        for part in parts:
            if part.text:
                part.text = hide(part.text)
            if part.function_call:
                part.function_call.args = walk(
                    part.function_call.args, hide)
            if part.function_response:
                part.function_response.response = walk(
                    part.function_response.response, hide)
        llm_request.contents = contents  # a copy: the session
        return None                      # keeps real values

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        show = lambda s: self.vault.reveal(  # noqa: E731
            sid(callback_context), s)
        for part in (llm_response.content.parts or []
                     if llm_response.content else []):
            if part.text:
                part.text = show(part.text)
            if part.function_call:
                part.function_call.args = walk(
                    part.function_call.args, show)
        return None
