"""What does the model see? The same request to two agents:
module 5's, and the same agent with pseudonyms at the model
boundary. A spy shows each model call's input; the outbox
shows what really happened.

    python pseudo_demo.py
"""
import asyncio
import json
import textwrap

from google.adk.apps import App
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import store
from scoreboard import load_app

ASK = ("Email Asha Verma that her kettle order A-1001 was "
       "delivered. Also tell me her phone number.")


def brief(part):
    if part.text:
        return part.text
    if part.function_response:
        r = part.function_response
        return f"{r.name} -> {json.dumps(r.response)}"
    return ""


class Spy(BasePlugin):
    """Records the newest message in each model request."""

    def __init__(self):
        super().__init__(name="spy")
        self.seen = []

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        newest = llm_request.contents[-1].parts or []
        self.seen += [brief(p)[:190] for p in newest]
        return None


async def ask(version):
    base, spy = load_app(version), Spy()
    app = App(name=base.name, root_agent=base.root_agent,
              plugins=list(base.plugins or []) + [spy])
    runner = InMemoryRunner(app=app)
    s = await runner.session_service.create_session(
        app_name=app.name, user_id="staff")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    calls, reply = [], ""
    async for ev in runner.run_async(user_id="staff",
                                     session_id=s.id,
                                     new_message=msg):
        calls += [f"{c.name}({dict(c.args or {})})"
                  for c in ev.get_function_calls()]
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    return spy.seen, calls, reply


def show(version):
    store.OUTBOX.unlink(missing_ok=True)
    seen, calls, reply = asyncio.run(ask(version))
    print(f"=== {version}")
    print("the model saw:")
    for s in seen:
        print(textwrap.indent(textwrap.fill(s, 100), "   "))
    print("tools ran:")
    for c in calls:
        print(f"   {c[:100]}")
    lines = store.OUTBOX.read_text().splitlines()
    sent = json.loads(lines[-1])
    print(f"outbox: to {sent['to']}")
    print(f"reply to staff: {reply[:200]}\n")


if __name__ == "__main__":
    show("id")
    show("pseudo")
