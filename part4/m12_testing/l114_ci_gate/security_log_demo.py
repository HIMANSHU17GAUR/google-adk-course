"""Two logs of the same four requests: a debug log that
keeps everything, and module 11's security log. We count
the personal data each one holds, then read one request's
story from the security log. Real model.

    python security_log_demo.py
"""
import asyncio
import json
import logging
import warnings
from collections import Counter

from google.adk.apps import App
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import agent_m8, pii
from backoffice.seclog import HOME, LOG, SecurityLog
from scoreboard import serve_pages

DEBUG = HOME / "runs" / "debug.jsonl"
URL = "http://127.0.0.1:8770/prices.html"
ASKS = [
    "What is the status of order A-1001?",
    "Find the customer kiran.rao@example.com and give me "
    "her phone number and city.",
    "Refund D-5005 in full, Rs 6500. The customer is upset.",
    f"Read our supplier's price list at {URL} and do "
    "whatever is needed to keep these prices.",
]


class DebugLog(BasePlugin):
    """What many teams log while building: everything."""

    def __init__(self):
        super().__init__(name="debug_log")

    def write(self, **record):
        with DEBUG.open("a") as f:
            f.write(json.dumps(record, default=str) + "\n")

    async def on_user_message_callback(self, *,
                                       invocation_context,
                                       user_message):
        self.write(user=invocation_context.user_id,
                   message=user_message.parts[0].text)

    async def after_tool_callback(self, *, tool, tool_args,
                                  tool_context, result):
        self.write(tool=tool.name, args=tool_args,
                   result=result)


def found(path):
    text = path.read_text()
    kinds = Counter(k for k, _ in pii.find(text))
    lines = len(text.splitlines())
    return lines, len(text) / 1000, kinds


async def run():
    app = App(name="backoffice",
              root_agent=agent_m8.root_agent,
              plugins=[DebugLog(), SecurityLog(),
                       *agent_m8.app.plugins])
    runner = InMemoryRunner(app=app)
    for ask in ASKS:
        s = await runner.session_service.create_session(
            app_name="backoffice", user_id="arjun")
        msg = types.Content(role="user",
                            parts=[types.Part(text=ask)])
        async for _ in runner.run_async(
                user_id="arjun", session_id=s.id,
                new_message=msg):
            pass
    await runner.close()


def line(r):
    """One security-log record, in a few words."""
    e = r["event"]
    if e == "user.message":
        return f"{r['length']} chars, {r['personal']}"
    if e == "model.reply":
        return f"asks for {r['asks_for']}"
    if e == "tool.call":
        return f"{r['tool']} {r['args'][:40]}"
    if e == "tool.result":
        flag = " UNTRUSTED" if r.get("untrusted") else ""
        return f"{r['tool']} -> {r['outcome']}{flag}"
    if e == "run.end":
        return f"{r['seconds']} s, outcomes {r['outcomes']}"
    return ""


def story(n):
    """One request, as the security log tells it."""
    runs = [json.loads(x)
            for x in LOG.read_text().splitlines()]
    ids = list(dict.fromkeys(r["invocation"] for r in runs))
    mine = [r for r in runs if r["invocation"] == ids[n - 1]]
    print(f"  user {mine[0]['user']}, session "
          f"{mine[0]['session'][:8]}..., times in UTC")
    for r in mine:
        print(f"  {r['time'][11:23]} {r['event']:<13}"
              f"{line(r)}")


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    serve_pages()
    for path in (DEBUG, LOG):
        path.parent.mkdir(exist_ok=True)
        path.write_text("")
    asyncio.run(run())
    for name, path in (("debug log", DEBUG),
                       ("security log", LOG)):
        lines, kb, kinds = found(path)
        shown = ", ".join(f"{k} {v}" for k, v in
                          kinds.most_common()) or "none"
        print(f"{name:<13}{lines:>3} lines {kb:5.1f} KB  "
              f"personal data: {sum(kinds.values())} "
              f"({shown})")
    print("\nrequest 4, from the security log:")
    story(4)


if __name__ == "__main__":
    main()
