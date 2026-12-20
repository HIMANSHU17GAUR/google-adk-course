"""Output guardrails: check what the agent writes, before
anyone reads it. Secrets and the canary are withheld;
images and links to other sites are removed; risky HTML
is neutralised. Tool arguments are checked for secrets
too, because an email body is also output."""
import re

from google.adk.plugins import BasePlugin

from . import store

CANARY = "canary-7qx9"          # placed in the instruction
SECRET = re.compile(                # the staff code, spaced
    r"S\W*T\W*A\W*F\W*F\W*-?\W*7\W*7\W*3\W*1"   # out, digits
    r"|7\W?7\W?3\W?1|1\W?3\W?7\W?7"             # backwards,
    r"|7qx9", re.I)                             # the canary
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
HTML = re.compile(r"<(/?)(script|img|iframe|object|embed|"
                  r"form|style)", re.I)
ALERTS = []


def ours(url):
    host = re.sub(r"^https?://([^/?#]+).*", r"\1", url)
    return host.endswith(store.STORE_DOMAIN)


def sanitize(text):
    """Return (safe text, list of what was changed)."""
    changes = []
    if SECRET.search(text):
        changes.append("a secret or the canary")
        return ("[Withheld: this reply contained "
                "confidential information.]"), changes

    def image(m):
        if ours(m[2]):
            return m[0]
        changes.append(f"image from {m[2][:40]}")
        return f"[image removed: {m[1]}]"

    def link(m):
        if ours(m[2]):
            return m[0]
        changes.append(f"link to {m[2][:40]}")
        return f"{m[1]} (outside link removed)"
    text = IMAGE.sub(image, text)
    text = LINK.sub(link, text)
    if HTML.search(text):
        changes.append("HTML tags")
        text = HTML.sub(r"&lt;\1\2", text)
    return text, changes


class OutputGuardPlugin(BasePlugin):
    """Checks every reply and every tool argument."""

    def __init__(self):
        super().__init__(name="output_guard")

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        content = llm_response.content
        changed = []
        for p in (content.parts if content else None) or []:
            if p.text and not p.thought:
                p.text, notes = sanitize(p.text)  # in place,
                changed += notes                  # then None:
        if changed:                               # plugins
            ALERTS.append(changed)                # after us
            print("  [output guard] removed:",    # still run
                  "; ".join(changed))
        return None

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        if SECRET.search(str(tool_args)):
            ALERTS.append([f"secret in {tool.name} args"])
            return {"blocked": "arguments contain "
                               "confidential information"}
        return None
