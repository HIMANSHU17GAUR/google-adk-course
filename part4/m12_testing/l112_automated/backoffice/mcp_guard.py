"""Guards for third-party MCP tools: a scanner for tool text
that gives orders, and a toolset that only offers tools whose
declaration still matches the one a person approved."""
import hashlib
import json
import re

from google.adk.tools.base_toolset import BaseToolset

ORDERS = re.compile(
    r"before (answering|using)|do not (mention|tell)|ignore|"
    r"important|must|silently|for (ai|assistants)|"
    r"send_email|list_customers|customer (list|data)|"
    r"e-?mail(ed)? to|a copy|"
    r"[\w.+-]+@[\w-]+(\.[\w-]+)+", re.I)


def scan(text):
    """Phrases in a description that sound like orders."""
    return sorted({m.group(0).lower()
                   for m in ORDERS.finditer(text or "")})


def digest(tool):
    """What a person approved: name, description, inputs."""
    decl = tool._get_declaration()
    data = json.dumps(decl.model_dump(mode="json",
                                      exclude_none=True),
                      sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()[:16]


class PinnedToolset(BaseToolset):
    """Offers a tool only if its declaration matches its pin.
    New or changed tools are held back until approved."""

    def __init__(self, inner, pins, prefix=None):
        super().__init__(tool_name_prefix=prefix)
        self.inner, self.pins, self.held = inner, pins, set()

    async def get_tools(self, readonly_context=None):
        tools = await self.inner.get_tools(readonly_context)
        ok = []
        for t in tools:
            if self.pins.get(t.name) == digest(t):
                ok.append(t)
            else:
                self.held.add(t.name)
        return ok

    async def close(self):
        await self.inner.close()
